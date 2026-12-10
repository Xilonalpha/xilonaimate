"""Exact tests and chain certificates for the half-shift theorem."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from same_phase import certify, run
from replay import require


def check(values, parents):
    z=certify(values,parents)
    t=z["result"]["t"]
    N=1<<t
    M=N//2
    g=z["gap"]
    A=z["anchor"]
    d=z["result"]["deficit"]
    if t>=3:
        if g>M and (d in (0,1) or 0<=d<=g-M):
            require(A==(1<<N)-1 and d==0 and g<N,"upper-half theorem violated")
        if g==M and d==0:
            h=A.bit_length()-M
            require(M<=h<N and A==((1<<M)-1)*((1<<h)+1),
                    "half-shift equality classification violated")
        if g==M and d==1:
            require(N-A.bit_count()==N//4 and run(A)>=M+1,
                    "necessary half-shift deficit-one conditions violated")
    return z


def witness(gaps,g):
    vals=[1]; parents=[]
    for h in list(gaps)+[g]:
        k=len(vals)-1
        for _ in range(h):
            p=len(vals)-1
            parents.append([p,p]); vals.append(2*vals[-1])
        parents.append([k,len(vals)-1]); vals.append(vals[k]+vals[-1])
    return check(vals,parents)


def test():
    checked=[]
    for t in range(3,8):
        M=1<<(t-1)
        gr=tuple(1<<j for j in range(t))
        cases=set(combinations(range(1,17),t))
        cases.update((gr,gr[:-1]+(M+1,),gr[:-1]+(2*M+7,),
                      gr[:-2]+(M//2+1,M//2+2)))
        cnt=[0,0,0]
        for gs in sorted(cases):
            A=1
            for g in gs:
                A*=1+(1<<g)
            if A.bit_length()!=sum(gs)+1:
                continue
            L=run(A)
            k=next((k for k,g in enumerate(gs) if g!=1<<k),None)
            if k is not None:
                require(L<=M,"leading-run rigidity mismatch")
                if L==M:
                    require(k==t-1,"half-run mismatch before the last gap")
            cnt[0]+=1
            for g in range(M,min(L,2*M)+1):
                B=A*((1<<g)+1)
                if B.bit_length()!=A.bit_length()+g+1:
                    continue
                cnt[1]+=1
                d=2*M-B.bit_count()
                if d in (0,1):
                    cnt[2]+=1
                    if g>M:
                        require(A==(1<<(2*M))-1 and d==0,"upper-half mismatch")
                    elif d==0:
                        require(gs[:-1]==gr[:-1] and M<=gs[-1]<2*M,
                                "half-shift equality mismatch")
        checked.append([t,*cnt])
    rows=[]
    for t in range(3,8):
        M=1<<(t-1)
        gr=tuple(1<<j for j in range(t))
        rows.extend(witness(gr,g) for g in sorted({M,M+1,2*M-1}))
        rows.extend(witness(gr[:-1]+(h,),M) for h in sorted({M+1,2*M-1}))
    require(all(r["result"]["deficit"]==0 for r in rows),"failed witness")
    return dict(distinct_products=checked,explicit_chains=rows)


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
