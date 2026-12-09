"""Finite families of rigorous necessary conditions on pure prefix gaps.

Thresholds specify only boxes that are forbidden. They do not truncate
the infinite range of any pure factor or claim exhaustive graph search.
"""
from functools import lru_cache
from fractions import Fraction
from itertools import combinations_with_replacement
from math import prod


@lru_cache(None)
def product_of(gaps):
    return prod((1+Fraction(1,1<<g) for g in gaps),start=Fraction(1))


@lru_cache(None)
def patterns(n,r,window=6):
    if n<1 or n>11 or r<0 or r>n or window<1:
        raise ValueError('bad profile')
    lower=1<<r
    upper=2*lower
    small=[]
    if product_of((1,)*n)>=upper:
        for k in range(1,n+1):
            if product_of((1,)*k)<upper:continue
            for t in combinations_with_replacement(range(1,window+1),k):
                if product_of(t)<upper or product_of(t[:-1])>=upper:continue
                for j in range(k):
                    if t[j]==window or (j+1<k and t[j]+1>t[j+1]):continue
                    other=t[:j]+(t[j]+1,)+t[j+1:]
                    if product_of(other)>=upper:break
                else:
                    small.append(t)
    large=[]
    if r and product_of((window,)*n)<lower:
        for t in combinations_with_replacement(range(1,window+1),n):
            if product_of(t)>=lower:continue
            for j in range(n):
                if t[j]==1 or (j and t[j]-1<t[j-1]):continue
                other=t[:j]+(t[j]-1,)+t[j+1:]
                if product_of(other)<lower:break
            else:
                large.append(t)
    return tuple(small),tuple(large)


def violates(sorted_gaps,small,large):
    return any(all(a<=b for a,b in zip(sorted_gaps,t)) for t in small) or any(
        all(a>=b for a,b in zip(sorted_gaps,t)) for t in large)


def pure_prefix(graph,window=6):
    rises=0
    conf=[]
    for j,(p,q) in enumerate(graph.parents,1):
        if p!=q or p!=j-1:break
        rises+=graph.rises[j-1]
        gaps=[f'(- d{i} u{i+1})' for i in range(j)]
        small,large=patterns(j,rises,window)
        for t in small:
            atoms=[]
            for i,limit in enumerate(t,1):
                if i<len(t) and t[i]==limit:continue
                xs=' '.join(f'(ite (<= {g} {limit}) 1 0)' for g in gaps)
                atoms.append(f'(>= (+ {xs}) {i})')
            clause=atoms[0] if len(atoms)==1 else f"(and {' '.join(atoms)})"
            conf.append(f'(assert (not {clause}))')
        for t in large:
            atoms=[]
            for i,limit in enumerate(t):
                if i and t[i-1]==limit:continue
                xs=' '.join(f'(ite (>= {g} {limit}) 1 0)' for g in gaps)
                atoms.append(f'(>= (+ {xs}) {j-i})')
            clause=atoms[0] if len(atoms)==1 else f"(and {' '.join(atoms)})"
            conf.append(f'(assert (not {clause}))')
    return '\n'.join(conf)
