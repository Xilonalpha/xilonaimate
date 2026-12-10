"""Structural replay of the exact 3/4 prefix and half-boundary exclusion."""
import argparse
from itertools import combinations, combinations_with_replacement
import json
from pathlib import Path
from half_shift import check as check_cut
from replay import replay_chain, require
from same_phase import odd


def tz(n):
    return (n & -n).bit_length()-1


def describe_prefix(values, parents):
    r=replay_chain(values,parents)
    t=r["s"]
    N=1<<t
    require(r["f"]==t and t>=2 and r["weight"]==3*N//4,
            "need exact three-quarter prefix with no nonliteral rises")
    s=[i+1-v.bit_length() for i,v in enumerate(values)]
    small={s[i]:i for i in range(1,len(s)) if s[i]>s[i-1]}
    gaps={}
    stale=[]
    for j,i in small.items():
        p,q=parents[i-1]
        if min(s[p],s[q])<j-1:
            stale.append(j)
        else:
            require(odd(values[p])==odd(values[q]), "phase bases disagree")
            gaps[j]=abs(values[p].bit_length()-values[q].bit_length())
            require(gaps[j]>0,"expected distinct shifts")
    A=odd(values[-1])
    if not stale:
        gs=list(gaps.values())
        dup=next((g for g in gs if gs.count(g)>1),None)
        if dup is None:
            e=1
            for g in gs: e *= (1<<g)+1
            require(e==A,"distinct product mismatch")
            return dict(kind="pure_distinct",gaps=gs,A=A,t=t)
        gs.remove(dup); gs.remove(dup)
        tri=[0,dup+1,2*dup]
        typ="repeated_gap"
    else:
        require(len(stale)==1,"exact three-quarter prefix has extra stale step")
        k=stale[0]
        p,q=sorted(parents[small[k]-1],key=lambda j:s[j])
        require([s[p],s[q]]==[k-2,k-1],"stale parent phases disagree")
        a,b=tz(values[p]),tz(values[q])
        m=min(a,b)
        tri=sorted([a-m,b-m,b-m+gaps[k-1]])
        gs=[g for j,g in gaps.items() if j!=k-1]
        typ="stale"
    require(0==tri[0]<tri[1]<tri[2] and len(gs)==t-2, "wrong factors")
    support=set(tri)
    for g in gs:
        shifted={x+g for x in support}
        require(not support&shifted,"collision in the trinomial certificate")
        support |= shifted
    require(sum(1<<j for j in support)==A and len(support)==3*N//4,
            "trinomial formula disagrees")
    return dict(kind=typ,ternary=tri,gaps=gs,A=A,t=t)


def lift(vals,pa,g):
    vals=vals.copy(); pa=pa.copy()
    k=len(vals)-1
    for _ in range(g):
        p=len(vals)-1
        pa.append([p,p]); vals.append(2*vals[-1])
    pa.append([k,len(vals)-1]); vals.append(vals[k]+vals[-1])
    return vals,pa


def test():
    observed={}
    def dfs(vals, pa):
        t=len(vals)-vals[-1].bit_length()
        if t>=2 and vals[-1].bit_count()==3*(1<<(t-2)):
            z=describe_prefix(vals,pa)
            kind=z["kind"]
            observed[kind]=observed.get(kind,0)+1
        if len(vals)==9:
            return
        for p,q in combinations_with_replacement(range(len(vals)),2):
            x=vals[p]+vals[q]
            if vals[-1]<x<=40 and (x.bit_length()==vals[-1].bit_length() or x==2*vals[-1]):
                dfs(vals+[x],pa+[[p,q]])
    dfs([1],[])

    trinomials=near=0
    for t in range(3,7):
        M=1<<(t-1)
        for b,c in combinations(range(1,13),2):
            for gs in combinations(range(1,13),t-2):
                support={0,b,c}
                for g in gs:
                    ext={x+g for x in support}
                    if ext&support:
                        break
                    support |= ext
                else:
                    trinomials+=1
                    G=max(support)
                    near+=int(set(range(G-M,G+1))<=support)
                    require(not (set(range(G-M,G+1))<=support and
                                 support & {x+M for x in support} == {G}),
                            "trinomial obstruction violated")
    witnesses=[]
    for a,p in (([1,2,4,5,7],[[0,0],[1,1],[0,2],[1,3]]),
                ([1],[])):
        if len(a)==1:
            a,p=lift(a,p,2); a,p=lift(a,p,2)
        for g in (16,32,64):
            a,p=lift(a,p,g)
            witnesses.append(describe_prefix(a,p))
    return dict(prefix_counts=observed,distinct_direct_sums=trinomials,
                long_run_cases=near,examples=witnesses)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("certificate",type=Path,nargs="?")
    cli.add_argument("--test",action="store_true")
    args=cli.parse_args()
    if args.test:
        r=test()
    else:
        d=json.loads(args.certificate.read_bytes())
        r=check_cut(d["values"],d["parents"])
        t=r["result"]["t"]
        require(not (t>=3 and r["gap"]==1<<(t-1) and r["result"]["deficit"]==1),
                "half-shift deficit one is impossible")
    print(json.dumps(r,sort_keys=True,indent=2))
