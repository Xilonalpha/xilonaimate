"""Reproduce the two adjacent quarter-boundary classifications."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from cut_inputs import check_first
from mixed_phase import lift
from same_phase import odd
from replay import require


def identify(t,a,r,d):
    m=1<<(t-2)
    g=a.bit_length()-r.bit_length()
    if not (t>=4 and g==m+1 and d in (0,1) or
            t>=4 and g==m and d in (0,1) and 4*m-a.bit_count()<m):
        return None
    require(d==0,"deficit one in classified quarter range")
    A=odd(a); R=odd(r)
    u=a.bit_length()-A.bit_length()
    D=(1<<(2*m))-1
    h=A.bit_length()-2*m
    if h>=2*m+g and A==D*((1<<h)+1) and R==D and r==D<<(u+h-g):
        return dict(family="two_blocks",h=h,g=g)
    require(g==m,"four blocks outside quarter equality case")
    core=(1<<m)-1
    for h in range(m+1,2*m):
        k=A.bit_length()-m-h
        if k>=h+2*m and A==core*((1<<h)+1)*((1<<k)+1):
            U=core*((1<<h)+1)
            if R==U and r==U<<(u+k-m):
                return dict(family="four_blocks",h=h,k=k,g=g)
    raise ValueError(f"unclassified t={t}, g={g}, A={A}, R={R}")


def check(values,parents):
    z=check_first(values,parents)
    t=z["t"]
    require(z["operand_phases"]==[t,t-1],"not a consecutive-phase rise")
    p,q=sorted(parents[z["vertex"]-1],reverse=True)
    return dict(cut=z,classification=identify(t,values[p],values[q],z["deficit"]))


def witness(t,g,h,k=None):
    a,p=[1],[]
    n=t-1 if k is None else t-2
    for i in range(n):
        lift(a,p,1<<i)
    if k is not None:
        lift(a,p,h)
    last=h if k is None else k
    old=lift(a,p,last)
    p.append([old+last-g,len(a)-1]); a.append(a[old+last-g]+a[-1])
    z=check(a,p)
    require(z["classification"] is not None,"missing quarter-range witness")
    return z


def test():
    checked=[]
    for t in range(4,8):
        m=1<<(t-2)
        core=tuple(1<<j for j in range(t-2))
        products=set(combinations(range(1,17),t))
        products.update(core+(m,h) for h in range(2*m,4*m+2))
        for h in (m+1,m+2,2*m-1,2*m,2*m+1):
            products.update(core+(h,k) for k in range(max(h+1,h+m-3),h+2*m+5))
        n=near=0
        for gs in sorted(products):
            A=1
            for j in gs:
                A *= (1<<j)+1
            if A.bit_length()!=sum(gs)+1:
                continue
            for j in gs:
                U=A//((1<<j)+1)
                for g in (m,m+1):
                    a=A<<max(0,g-j); r=U<<max(0,j-g); v=a+r
                    if v.bit_length()!=a.bit_length()+1:
                        continue
                    d=4*m-v.bit_count()
                    n+=1
                    if d in (0,1):
                        z=identify(t,a,r,d)
                        near+=int(z is not None)
        checked.append([t,n,near])
    rows=[]
    for t in range(4,8):
        m=1<<(t-2)
        rows.append(witness(t,m+1,3*m+1))
        if t>=4:
            rows.append(witness(t,m,3*m))
            for h in (m+1,2*m-1):
                rows.append(witness(t,m,h,k=h+2*m))
    return dict(numerical_tests=checked,explicit_certificates=rows)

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
