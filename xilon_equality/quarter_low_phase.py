"""Reproduce the two t=3 witnesses and audit bounded boundary forms."""
from itertools import combinations,combinations_with_replacement
import json
from cut_inputs import check_first
from mixed_phase import lift


def witness(g):
    a,p=[1],[]
    gs=(2,4,5) if g==0 else (1,3,6)
    for h in gs[:-1]:
        lift(a,p,h)
    old=lift(a,p,gs[-1])
    r=old+gs[-1]-g
    p.append([r,len(a)-1]); a.append(a[r]+a[-1])
    z=check_first(a,p)
    assert z["operand_phases"]==[3,2] and z["deficit"]==1
    assert a[-2].bit_length()-a[r].bit_length()==g
    return dict(g=g,A=a[-2],R=a[r],B=a[-1],weight=a[-1].bit_count())


def assess(A,U):
    v=A.bit_length()-U.bit_length()-2
    a=A<<max(0,-v);r=U<<max(0,v);b=a+r
    if b.bit_length()==a.bit_length()+1:
        assert b.bit_count()!=7
        return 1
    return 0


def main():
    np=nt=0
    for gs in combinations_with_replacement(range(1,21),3):
        A=1
        for g in gs: A*=1+(1<<g)
        if A.bit_length()==sum(gs)+1:
            for j in set(gs):
                U=A//(1+(1<<j))
                np+=assess(A,U)
    for j in range(1,11):
        P=1+(1<<j)
        for b,c in combinations(range(1,24),2):
            A=P*(1+(1<<b)+(1<<c))
            if A.bit_count()!=6: continue
            for gap in (c,c-b):
                U=P*(1+(1<<gap))
                if U.bit_count()!=4: continue
                nt+=assess(A,U)
    print(json.dumps(dict(pure_rises=np,stale_family_rises=nt,
                          witnesses=[witness(0),witness(1)]),sort_keys=True,indent=2))


if __name__=="__main__":
    main()
