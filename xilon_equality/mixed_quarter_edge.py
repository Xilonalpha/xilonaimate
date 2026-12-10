"""Numerical differential tests at the mixed quarter boundary."""
import argparse
from itertools import combinations,combinations_with_replacement
import json
from pathlib import Path
from cut_inputs import check_first
from mixed_quarter import identify,witness
from replay import require


def condition(t,a,r,d):
    m=1<<(t-2)
    if t>=4 and a.bit_length()-r.bit_length()==m and d in (0,1):
        require(d==0,"deficit one at exact quarter boundary")
        return identify(t,a,r,d)
    return None


def check(values,parents):
    z=check_first(values,parents)
    t=z["t"]
    require(z["operand_phases"]==[t,t-1],"not a consecutive-phase rise")
    p,q=sorted(parents[z["vertex"]-1],reverse=True)
    return dict(cut=z,classification=condition(t,values[p],values[q],z["deficit"]))


def assess(t,A,U):
    m=1<<(t-2)
    delta=A.bit_length()-U.bit_length()-m
    a=A<<max(0,-delta); r=U<<max(0,delta); v=a+r
    if v.bit_length()!=a.bit_length()+1:
        return [0,0]
    d=4*m-v.bit_count()
    if d in (0,1):
        require(condition(t,a,r,d) is not None,"missing equality classification")
    return [1,int(d==0)]


def test():
    pure=[]; raw=[]
    for t in range(4,8):
        m=1<<(t-2)
        core=tuple(1<<j for j in range(t-2))
        cases=set(combinations_with_replacement(range(1,14),t))
        cases.update(core+(m+1,k) for k in range(m+1,2*m+3))
        cases.update(core+(h,k) for h in (m+1,2*m-1) for k in range(h+2*m-2,h+2*m+3))
        n=s=0
        for gs in sorted(cases):
            A=1
            for j in gs:
                A*=1+(1<<j)
            if A.bit_length()!=sum(gs)+1:
                continue
            for j in set(gs):
                x,y=assess(t,A,A//(1+(1<<j)))
                n+=x; s+=y
        pure.append([t,n,s])
        n=s=0
        Ps={((1<<m)-1)}
        for gs in combinations(range(1,9),t-2):
            P=1
            for j in gs:
                P*=1+(1<<j)
            if P.bit_count()==m:
                Ps.add(P)
        for P in Ps:
            ternary=set(combinations(range(1,13),2))
            if P==(1<<m)-1:
                ternary.update((b,c) for b in range(m,m+5)
                               for c in range(b+m,b+m+5))
            for b,c in sorted(ternary):
                A=P*(1+(1<<b)+(1<<c))
                if A.bit_count()!=3*m:
                    continue
                for j in (b,c,c-b):
                    U=P*(1+(1<<j))
                    if U.bit_count()!=2*m:
                        continue
                    x,y=assess(t,A,U)
                    n+=x; s+=y
        raw.append([t,n,s])
    rows=[]
    for t in range(4,8):
        m=1<<(t-2)
        rows.extend([witness(t,m,3*m),witness(t,m,m+1,k=3*m+1)])
    return dict(pure_product_checks=pure,shared_core_checks=raw,explicit_certificates=rows)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("certificate",type=Path,nargs="?")
    cli.add_argument("--test",action="store_true")
    args=cli.parse_args()
    if args.test:
        r=test()
    else:
        d=json.loads(args.certificate.read_bytes())
        r=check(d["values"],d["parents"])
    print(json.dumps(r,sort_keys=True,indent=2))
