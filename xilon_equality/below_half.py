"""Arithmetic and labelled-chain checks for the first separation below half."""
import argparse
from itertools import combinations
import json
from pathlib import Path
from half_boundary import lift
from same_phase import certify
from replay import require


def identify(t,A,d):
    M=1<<(t-1)
    D=(1<<M)-1
    if A%D==0:
        q=A//D-1
        if q>0 and q&(q-1)==0:
            h=q.bit_length()-1
            if (d==0 and (h==M or h>=2*M)) or (d==1 and h==M+1):
                return dict(family="two_blocks",h=h)
    if d==0:
        for i in range(t-1):
            j=1<<i
            P=D//((1<<j)+1)
            if A>P and (A-P)%D==0:
                q=(A-P)//D
                if q&(q-1)==0 and q.bit_length()-1>=2*M-1-j:
                    return dict(family="three_quarter",j=j,b=q.bit_length()-1)
    raise ValueError(f"unclassified anchor t={t}, A={A}, d={d}")


def check(values,parents):
    z=certify(values,parents)
    t=z["result"]["t"]
    d=z["result"]["deficit"]
    if t>=3 and z["gap"]==(1<<(t-1))-1 and d in (0,1):
        z["classification"]=identify(t,z["anchor"],d)
    return z


def witness(t,h=None,j=None,b=None):
    M=1<<(t-1)
    a,p=[1],[]
    for i in range(t-1):
        gap=1<<i
        if gap!=j:
            a,p=lift(a,p,gap)
    if h is not None:
        a,p=lift(a,p,h)
    else:
        source=len(a)-1
        a,p=lift(a,p,j)
        for _ in range(b):
            q=len(a)-1
            p.append([q,q]); a.append(a[-1]*2)
        p.append([source,len(a)-1]); a.append(a[source]+a[-1])
    a,p=lift(a,p,M-1)
    return check(a,p)


def test():
    checked=[]
    for t in range(3,7):
        M=1<<(t-1)
        n=near=0
        for b,c in combinations(range(1,21),2):
            for gs in combinations(range(1,15),t-2):
                V={0,b,c}
                for x in gs:
                    shifted={v+x for v in V}
                    if V&shifted:
                        break
                    V |= shifted
                else:
                    A=sum(1<<v for v in V)
                    B=A*((1<<(M-1))+1)
                    if B.bit_length()!=A.bit_length()+M:
                        continue
                    d=2*M-B.bit_count()
                    n+=1
                    if d in (0,1):
                        z=identify(t,A,d)
                        require(z["family"]=="three_quarter" and d==0,
                                "trinomial differential classification disagrees")
                        near+=1
        checked.append([t,n,near])
    rows=[]
    for t in range(3,8):
        M=1<<(t-1)
        for h in (M,M+1,2*M,2*M+3):
            z=witness(t,h=h)
            require(z["result"]["deficit"]==int(h==M+1),"incorrect two-block deficit")
            rows.append(z)
        for i in range(t-1):
            j=1<<i
            z=witness(t,j=j,b=2*M-1-j)
            require(z["classification"]["family"]=="three_quarter","missing repair witness")
            rows.append(z)
    probes=[]
    for t in range(3,10):
        M=1<<(t-1)
        D=(1<<M)-1
        n=near=0
        for i in range(t-1):
            j=1<<i
            P=D//((1<<j)+1)
            for b in range(max(P.bit_length(),2*M-1-j-8),2*M-1-j+9):
                A=P+(D<<b)
                B=A*((1<<(M-1))+1)
                if B.bit_length()==A.bit_length()+M:
                    n+=1
                    d=2*M-B.bit_count()
                    if d in (0,1):
                        z=identify(t,A,d)
                        require(z["family"]=="three_quarter","large repair probe disagrees")
                        near+=1
        probes.append([t,n,near])
    return dict(trinomial_tests=checked, explicit_certificates=rows, boundary_probes=probes)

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
