"""Exact periodic/full interaction law without materializing the anchor."""
import argparse
import json
from block_laws import periodic
from half_boundary import lift
from same_phase import certify
from replay import carries,require


def law(M,j,g,b):
    C=periodic(M,g,j)
    q=M-j
    require(b>=q,"anchor blocks are not disjoint")
    z=b-q
    if z>g:
        U=0
    else:
        delta=1+((1<<(g-q)) if g>=q else 0)
        U=(((1<<j)*((1<<g)+1))-delta)//(((1<<j)+1)<<z)
    require(0<=U<=1<<g,"invalid overlapping portion")
    E=g-((U&-U).bit_length()-1) if U else 0
    return dict(periodic_carries=C,overlap=U,interaction_carries=E,deficit=C+E)


def witness(t,g,j,b):
    a,p=[1],[]
    for i in range(t-1):
        gap=1<<i
        if gap!=j:
            a,p=lift(a,p,gap)
    source=len(a)-1
    a,p=lift(a,p,j)
    for _ in range(b):
        k=len(a)-1
        p.append([k,k]); a.append(a[-1]*2)
    p.append([source,len(a)-1]); a.append(a[source]+a[-1])
    a,p=lift(a,p,g)
    return certify(a,p)


def test():
    checked=[]
    for t in range(3,10):
        M=1<<(t-1)
        D=(1<<M)-1
        n=live=one=hole=0
        for i in range(t-1):
            j=1<<i
            P=D//(1+(1<<j))
            for g in range(1,M):
                L=P*((1<<g)+1)
                Q=D*((1<<g)+1)
                for z in range(g+3):
                    b=M-j+z
                    predicted=law(M,j,g,b)
                    B=L+(Q<<b)
                    require(B.bit_length()==b+M+g+1,"incorrect rise")
                    require(predicted["overlap"]==L>>b and
                            predicted["deficit"]==2*M-B.bit_count(),
                            "bit count disagrees with interaction law")
                    if t<=5:
                        require(predicted["interaction_carries"]==carries(Q,L>>b),
                                "direct outgoing carries disagree")
                    n+=1
                    live+=int(predicted["interaction_carries"]>0)
                    one+=int(predicted["deficit"]==1)
                    hole+=int(predicted["overlap"]==1<<g)
        checked.append([t,n,live,one,hole])
    rows=[]
    for t in range(3,8):
        M=1<<(t-1)
        for g,b in ((1,M-1),(1,M),(M-2,2*M-2)):
            z=witness(t,g,j=1,b=b)
            require(z["result"]["deficit"]==law(M,1,g,b)["deficit"],
                    "explicit chain disagrees")
            rows.append(z)
    symbolic=law(1<<99,1,1,(1<<99)-1)
    require(symbolic["deficit"]==1,"t=100 symbolic witness disagrees")
    return dict(interaction_checks=checked,explicit_certificates=rows,
                symbolic_t100=symbolic)

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--test",action="store_true",required=True)
    cli.parse_args()
    print(json.dumps(test(),sort_keys=True,indent=2))
