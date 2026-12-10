"""Consecutive-phase first-rise certificates and differential tests."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from cut_inputs import check_first
from replay import require
from same_phase import odd


def relation(t,a,r,d):
    M=1<<(t-1)
    g=a.bit_length()-r.bit_length()
    if t<3 or d not in (0,1) or not (g>=M//2+2 or (t==3 and g==3)):
        return None
    h=odd(a).bit_length()-M
    require(d==0 and g<=M-1 and h>=M+g,"mixed-phase theorem violated")
    D=(1<<M)-1
    require(odd(a)==D*((1<<h)+1) and odd(r)==D,"mixed-phase factors disagree")
    u=a.bit_length()-odd(a).bit_length()
    require(r==D<<(u+h-g),"mixed-phase relative offset disagrees")
    return dict(g=g,h=h,M=M)


def check(values,parents):
    z=check_first(values,parents)
    t=z["t"]
    require(z["operand_phases"]==[t,t-1],"not a consecutive-phase rise")
    p,q=sorted(parents[z["vertex"]-1],reverse=True)
    return dict(cut=z,classified=relation(t,values[p],values[q],z["deficit"]))


def lift(a,p,g):
    k=len(a)-1
    for _ in range(g):
        i=len(a)-1
        p.append([i,i]); a.append(a[-1]*2)
    p.append([k,len(a)-1]); a.append(a[k]+a[-1])
    return k


def witness(t,g,h):
    a,p=[1],[]
    for i in range(t-1):
        lift(a,p,1<<i)
    u=lift(a,p,h)
    p.append([u+h-g,len(a)-1]); a.append(a[u+h-g]+a[-1])
    w=check(a,p)
    require(w["classified"] is not None, "expected a classified witness")
    return w


def test():
    checked=[]
    for t in range(3,7):
        M=1<<(t-1)
        gr=tuple(1<<j for j in range(t-1))
        products=set(combinations(range(1,14),t))
        products.update(gr+(h,) for h in range(M,2*M+3))
        counts=[0,0]
        for gs in sorted(products):
            A=1
            for j in gs:
                A *= 1+(1<<j)
            if A.bit_length()!=sum(gs)+1:
                continue
            for j in gs:
                R=A//(1+(1<<j))
                for g in range(3 if t==3 else M//2+2,M+1):
                    a=A<<max(0,g-j); r=R<<max(0,j-g)
                    v=a+r
                    if v.bit_length()!=a.bit_length()+1:
                        continue
                    d=2*M-v.bit_count()
                    counts[0]+=1
                    if d in (0,1):
                        relation(t,a,r,d)
                        counts[1]+=1
        checked.append([t,*counts])
    rows=[]
    for t in range(3,8):
        M=1<<(t-1)
        for g in sorted({3 if t==3 else M//2+2,M-1}):
            for h in (M+g,M+g+5):
                rows.append(witness(t,g,h))
    return dict(checked_products=checked,explicit_certificates=rows)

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
