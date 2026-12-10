"""Deterministic exact control cases; experiment bounds are not theorem bounds."""
from itertools import combinations_with_replacement
from replay import replay_chain,product_trace
from family import certificate,replay_family
import json


def witness(values):
    P=[]
    for i,t in enumerate(values[1:], 1):
        P.append(next((p,q) for p in range(i-1,-1,-1) for q in range(p,-1,-1)
                      if values[p]+values[q]==t))
    return dict(values=values,parents=P)


def product_chain(gaps,base=None):
    a=list(base["values"]) if base else [1]
    p=list(base["parents"]) if base else []
    for d in gaps:
        k=len(a)-1
        for _ in range(d):
            p.append((len(a)-1,)*2);a.append(2*a[-1])
        p.append((k,len(a)-1));a.append(a[-1]+a[k])
    return dict(values=a,parents=p)


def controls():
    return [
        ("known_saturation_prime", witness([1,2,4,5,9,18,23]), (2,4,0)),
        ("non_star_saturator", witness([1,2,3,6,12,15,24,39]), (2,4,0)),
        ("deficit_recovery", witness([1,2,3,5,8,13,26,39]), (2,4,0)),
        ("sharp_quarter_deficit", witness([1,2,4,5,7]), (2,3,1)),
        ("pure_equality", product_chain([1,2,4,8]), (4,16,0)),
        ("pure_one_carry", product_chain([2,4,6]), (3,7,1)),
    ]


def run():
    data=[]
    for name,q,want in controls():
        R=replay_chain(**q)
        assert tuple(R[k] for k in ("s","weight","deficit"))==want
        if name=="deficit_recovery":
            assert R["prefix_deficits"][-2]==1
            assert R["ledger"][0]["kind"]=="cut"
            assert R["ledger"][0]["borrow_gap_budget"]>=R["ledger"][0]["leading_gap"]
        data.append(dict(name=name,certificate=q,s=R["s"],f=R["f"],weight=R["weight"],deficit=R["deficit"]))
    cases=realized=one=0
    for s in range(1,7):
        for gaps in combinations_with_replacement(range(1,10),s):
            p=product_trace(gaps)
            n=1
            for d in gaps:n*=1+(1 << d)
            assert p["weight"]==n.bit_count()
            assert p["pure_chain_realizable"]==(n.bit_length()-1==sum(gaps))
            assert p["central_deficit_one"]==(p["deficit"]==1)
            cases+=1
            if p["pure_chain_realizable"]:realized+=1;one+=p["deficit"]==1
    for s in range(2,10):
        gaps=[1<<k for k in range(1,s)]+[(1<<s)-2]
        p=product_trace(gaps)
        assert p["pure_chain_realizable"] and p["deficit"]==1
    anchor=witness([1,2,4,8,12,13,26,39])
    for s in range(3,10):
        m=s-2;L=16*((1<<(m-1))-1)
        gaps=[16<<k for k in range(m-1)]+[L+3]
        p=product_trace(gaps,[0,1,2,5])
        assert p["deficit"]==1 and p["carries"]==[(L+5,1)]
        q=product_chain(gaps,anchor)
        z=replay_chain(**q)
        assert (z["s"],z["f"],z["weight"],z["deficit"])==(s,s+1,(1<<s)-1,1)
        assert q["values"][-1]%13==0 and q["values"][-1]%5!=0
        assert replay_family(certificate(s))["weight"]==z["weight"]
    # Sparse proof replay should not allocate an integer at maximal exponent.
    assert product_trace([1_000_000_000,2_000_000_000,3_000_000_000])["deficit"]==1
    symbolic=replay_family(certificate(100))
    assert symbolic["weight"]==(1<<100)-1 and symbolic["deficit"]==1
    return dict(symbolic_control_s=symbolic["s"],schema="xilon.equality.regression.v1",product_parameter_tuples=cases,
                realized_without_nonliteral_rises=realized,deficit_one=one,
                verified_constructive_family_s=list(range(2,10)),
                verified_nonbinomial_deficit_one_s=list(range(3,10)),control_witnesses=data)


if __name__=="__main__":
    print(json.dumps(run(),sort_keys=True,separators=(",",":")))
