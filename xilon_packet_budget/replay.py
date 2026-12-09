"""Independent recursive enumerator of component binade envelopes."""
from fractions import Fraction
from collections import defaultdict
from itertools import combinations
from math import prod

def replay(p,terms,lo,hi,need=513,required=4):
    pure={i for i,q in enumerate(p) if q==i}
    all_groups=defaultdict(set)
    for term in terms:
        all_groups[term-pure].add(term&pure)
    packets=[]
    for shift,submonomials in all_groups.items():
        variables=set().union(*submonomials)
        power={frozenset(c) for size in range(len(variables)+1) for c in combinations(variables,size)}
        if power!=submonomials:raise ValueError('bad packet factorization')
        lo_product=prod(1+(Fraction(1,1<<hi[i]) if hi[i] is not None else 0) for i in variables)
        hi_product=prod(1+Fraction(1,1<<lo[i]) for i in variables)
        scale=1<<sum(lo[i] for i in shift)
        fixed=[i for i in variables if lo[i]==hi[i]]
        bound=prod(1+(1<<lo[i]) for i in fixed).bit_count()<<(len(variables)-len(fixed))
        states=[]
        for k in range(len(variables)+1):
            if hi_product<1<<k or lo_product>=1<<(k+1):continue
            w=min(bound,1<<(len(variables)-k)) if k and len(variables)-k<=9 else bound
            mass=Fraction(min(hi_product,1<<(k+1)),scale)
            states.append((mass,w,hi_product>=1<<(k+1)))
        if not states:return True
        packets.append(states)
    n=len(packets)
    suffix_m=[Fraction(0)]*(n+1)
    suffix_w=[0]*(n+1)
    for i in range(n-1,-1,-1):
        suffix_m[i]=suffix_m[i+1]+max(v for v,_,_ in packets[i])
        suffix_w[i]=suffix_w[i+1]+max(w for _,w,_ in packets[i])
    def viable(i,m,w,strict):
        if m+suffix_m[i]<required or w+suffix_w[i]<need:return False
        if i==n:return m>required or (m==required and not strict)
        return any(viable(i+1,m+v,w+c,strict or s) for v,c,s in packets[i])
    return not viable(0,Fraction(0),0,False)
