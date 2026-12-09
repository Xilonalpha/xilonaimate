"""Dyadic knapsack of possible component binades vs total weight cap."""
from fractions import Fraction
from math import prod

def level(q):
    k=q.numerator.bit_length()-q.denominator.bit_length()
    if q < (Fraction(1<<k) if k>=0 else Fraction(1,1<<-k)):k-=1
    return k

def packet_budget(layout,lo,hi,goal=512,required=4):
    # For equal mass, an open upper endpoint ranks below a closed one.
    dp={0:(Fraction(0),True)}
    for factors,shift in layout:
        lower=prod(1+(Fraction(1,1<<hi[i]) if hi[i] is not None else 0) for i in factors)
        upper=prod(1+Fraction(1,1<<lo[i]) for i in factors)
        F=Fraction(1,1<<sum(lo[i] for i in shift))
        m=len(factors)
        fixed=[lo[i] for i in factors if lo[i]==hi[i]]
        static=(prod(1+(1<<d) for d in fixed).bit_count())<<(m-len(fixed))
        states={}
        for k in range(level(Fraction(lower)),level(Fraction(upper))+1):
            bound=static
            if k>=1 and m-k<=9:bound=min(bound,1<<(m-k))
            threshold=1<<(k+1)
            point=(F*min(upper,threshold),upper<threshold)
            if bound not in states or point>states[bound]:states[bound]=point
        next={}
        for x,(a,c) in dp.items():
            for y,(b,d) in states.items():
                k=min(goal+1,x+y)
                point=(a+b,c and d)
                if k not in next or point>next[k]:next[k]=point
        dp=next
    a,c=dp.get(goal+1,(Fraction(-1),False))
    return a<required or (a==required and not c)
