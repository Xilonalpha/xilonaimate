"""Exact check for the large-separation same-phase theorem."""
import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path
from cut_inputs import check_first
from replay import carries, product_trace, require


def odd(n):
    return n//(n & -n)


def run(n):
    # Number of ones up to the first zero from the leading bit.
    return n.bit_length() - ((1 << n.bit_length())-1-n).bit_length()


def certify(values, parents):
    r = check_first(values, parents)
    t = r["t"]
    i = r["vertex"]
    require(r["operand_phases"] == [t,t], "not a same-phase cut")
    a,b = sorted(values[j] for j in parents[i-1])
    g=b.bit_length()-a.bit_length()
    A=odd(a)
    d=r["deficit"]
    N=1<<t
    require(g>=1 and b==a<<g, "same phase is not consecutive doubles")
    require(run(A)>=g, "leading run violated")
    require(r["carries"]>=g+1 and r["carries"]==N+d-2*(N-A.bit_count()),
            "carry budget violated")
    q=3 if t==3 else 5
    applies=(t>=3 and d in (0,1) and g>=N-q)
    if applies:
        require(A==(1<<N)-1 and d==0 and N-q<=g<N,
                "same-phase large-separation theorem violated")
        require(odd(values[i])==(1<<(N+g))+(1<<N)-1-(1<<g),
                "incorrect Mersenne endpoint formula")
    return dict(result=r, gap=g, leading_run=run(A), anchor=A,
                theorem_applies=applies)


def example(t,g):
    vals=[1]; parents=[]
    for gap in [1<<j for j in range(t)]+[g]:
        k=len(vals)-1
        for _ in range(gap):
            p=len(vals)-1
            parents.append([p,p]); vals.append(2*vals[-1])
        parents.append([k,len(vals)-1]); vals.append(vals[k]+vals[-1])
    return certify(vals,parents)


def test():
    degrees={}
    shifts=0
    for t in range(3,7):
        N=1<<t
        q=3 if t==3 else 5
        counts=[0,0,0]
        cases=set(combinations_with_replacement(range(1,11),t))
        dyadic=tuple(1<<j for j in range(t))
        one=tuple(1<<j for j in range(1,t))+(N-2,)
        prev=tuple(1<<j for j in range(1,t-1))+(N//2-2,)
        cases.update((dyadic,one,prev+(2*N,),tuple(2*g for g in dyadic)))
        for gs in sorted(cases):
            A=1
            for g in gs:
                A *= (1<<g)+1
            if A.bit_length()!=sum(gs)+1:
                continue
            e=N-A.bit_count()
            if not 0<=e<=q//2:
                continue
            traced=product_trace(gs)
            require(traced["weight"]==A.bit_count(), "independent replay disagrees")
            k=run(A)
            counts[e]+=1
            if e==0:
                require(k<=N//2 or A==(1<<N)-1, "saturated symmetry disagrees")
            else:
                require(k<=N//2, "small-deficit symmetry disagrees")
            for g in range(max(1,N-q),min(k,N+1)+1):
                B=A*((1<<g)+1)
                if B.bit_length() != A.bit_length()+g+1:
                    continue
                d=N-B.bit_count()
                shifts+=1
                require(d not in (0,1) or (A==(1<<N)-1 and d==0 and g<N),
                        "large-shift family disagrees")
        degrees[t]=counts
    witnesses=[]
    for t in range(3,8):
        q=3 if t==3 else 5
        for g in range((1<<t)-q,1<<t):
            r=example(t,g)
            require(r["theorem_applies"],"expected a saturated witness")
            witnesses.append(r)
    return dict(prefix_counts=degrees, large_shift_checks=shifts, witnesses=witnesses)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("certificate",type=Path,nargs="?")
    cli.add_argument("--test",action="store_true")
    args=cli.parse_args()
    if args.test:
        r=test()
    else:
        d=json.loads(args.certificate.read_bytes())
        r=certify(d["values"],d["parents"])
    print(json.dumps(r,sort_keys=True,indent=2))
