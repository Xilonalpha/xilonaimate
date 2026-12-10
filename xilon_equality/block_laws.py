"""Exact formulas for the two disjoint-block anchor constructions."""
import argparse
import json
from half_boundary import lift
from same_phase import certify
from replay import carries,require


def full(M,g,h):
    require(M>=4 and 0<g<M and h>=M,"invalid two-full-block parameters")
    return h-M if M<h<=M+g else 0


def periodic(M,g,j):
    require(M>=4 and 0<g<M and 0<j<=M//2 and j&(j-1)==0 and M%(2*j)==0,
            "invalid periodic parameters")
    K=M//(2*j)
    q,r=divmod(g,2*j)
    return 0 if r==j else j*max(0,K-q-int(r>j))


def witness(t,g,h=None,j=None,b=None):
    M=1<<(t-1)
    a,p=[1],[]
    for i in range(t-1):
        gap=1<<i
        if gap!=j:
            a,p=lift(a,p,gap)
    if h is not None:
        a,p=lift(a,p,h)
        d=full(M,g,h)
    else:
        source=len(a)-1
        a,p=lift(a,p,j)
        for _ in range(b):
            q=len(a)-1
            p.append([q,q]); a.append(a[-1]*2)
        p.append([source,len(a)-1]); a.append(a[source]+a[-1])
        d=periodic(M,g,j)
    a,p=lift(a,p,g)
    z=certify(a,p)
    require(z["result"]["deficit"]==d,"labelled witness disagrees")
    return z


def test():
    checked=[]
    for t in range(3,10):
        M=1<<(t-1)
        D=(1<<M)-1
        n=k=0
        for g in range(1,M):
            for h in range(M,2*M+2):
                A=D*(1+(1<<h)); B=A*(1+(1<<g))
                require(B.bit_length()==A.bit_length()+g+1,"full blocks do not rise")
                require(2*M-B.bit_count()==full(M,g,h),"full-block formula disagrees")
                n+=1
            for i in range(t-1):
                j=1<<i
                P=D//(1+(1<<j))
                b=M-1-j+g+2
                A=P+(D<<b); B=A*(1+(1<<g))
                require(B.bit_length()==A.bit_length()+g+1,"periodic blocks do not rise")
                d=periodic(M,g,j)
                require(2*M-B.bit_count()==d==carries(P,P<<g),"periodic formula disagrees")
                k+=1
        checked.append([t,n,k])
    rows=[]
    for t in range(3,8):
        M=1<<(t-1)
        g=M-2
        for h in (M,M+1,M+g,2*M):
            rows.append(witness(t,g,h=h))
        for i in range(t-1):
            j=1<<i
            rows.append(witness(t,g,j=j,b=M-1-j+g+2))
    M=1<<99
    symbolic=dict(t=100,periodic_deficit_one=periodic(M,M-2,1),
                  example_full_deficit=full(M,M-2,2*M-2))
    require(symbolic["periodic_deficit_one"]==1,"symbolic extension disagrees")
    return dict(block_checks=checked,explicit_certificates=rows,symbolic=symbolic)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--test",action="store_true",required=True)
    cli.parse_args()
    print(json.dumps(test(),sort_keys=True,indent=2))
