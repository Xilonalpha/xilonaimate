"""Reconstruct packets from monomial support; never use the producer's factor list."""
from collections import defaultdict
from fractions import Fraction
from itertools import combinations
from math import prod

def verified_packets(polynomial,parents):
    pure=frozenset(i for i,q in enumerate(parents) if i==q)
    split=defaultdict(set)
    for monomial in polynomial:
        split[monomial-pure].add(monomial&pure)
    result=[]
    for powers in split.values():
        variables=sorted(set().union(*powers))
        full={frozenset(c) for size in range(len(variables)+1) for c in combinations(variables,size)}
        if powers!=full:
            raise ValueError('not an independent factor packet')
        result.append(tuple(variables))
    return result

def bound(factors,lo,hi):
    if len(factors)==1:
        # Empty mixed-mask is always represented. A single packet means
        # there are no mixed monomials at all.
        return 2**(len(factors[0])-1)
    total=0
    for v in factors:
        fixed=[lo[i] for i in v if lo[i]==hi[i]]
        count=len(v)
        known=prod(1+(1<<x) for x in fixed)
        cap=known.bit_count()*(2**(count-len(fixed)))
        minimum=prod((1+Fraction(1,1<<hi[i]) if hi[i] is not None else Fraction(1)) for i in v)
        if minimum>=2:
            cap=min(cap,2**(count-1))
        total+=cap
    return total
