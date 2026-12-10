from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations
from collections import Counter
import json
# Full normalized product: two trinomials and six binomials.
# Distinct positive gaps necessary: a repeated gap in two factors
# loses >=1 of at most 9 terms, amplified to >=64 losses.
counts=Counter(); unresolved=[]
@lru_cache(maxsize=200000)
def loss(subset):
    n=1; full=1
    for f,m in subset:
        E=f[-1]; n*=sum(1<<(E-e) for e in (0,*f)); full*=m
    t=1
    for f,m in subset:t*=1+len(f)
    return (t-n.bit_count())*(576//full)>=64

def check(fs,changed):
    active=[(f,3 if i<2 else 2) for i,f in enumerate(fs) if f and i!=changed]
    current=(fs[changed],3 if changed<2 else 2)
    for r in range(len(active)+1):
        for subset in combinations(active,r):
            if loss(tuple(sorted((*subset,current)))):return False
    return True
def dfs(fs,last,P,changed=None):
    counts['nodes']+=1
    if changed is not None and not check(fs,changed):counts['loss']+=1;return
    rem=10-sum(map(len,fs))
    if P>=2:
        counts['unresolved']+=1;unresolved.append(fs);return
    if not rem:counts['magnitude']+=1;return
    g=last+1
    while True:
        # all remaining distinct gaps >=g; product <= P/(1-2^(1-g))
        if g>1 and P < 2*(1-Q(1,2**(g-1))):
            counts['tail']+=1;break
        seen=set()
        for i,f in enumerate(fs):
            cap=2 if i<2 else 1
            if len(f)==cap or (cap,f) in seen:continue
            seen.add((cap,f))
            old=1+sum((Q(1,2**e) for e in f),Q(0))
            new=list(fs);new[i]=f+(g,)
            dfs(tuple(new),g,P*(old+Q(1,2**g))/old,i)
        g+=1
if __name__=='__main__':
    dfs(((),)*8,0,Q(1))
    result={'counts':dict(counts),'unresolved':unresolved}
    print(counts)
    with open('/mnt/data/xilonai/results189.json','w') as f:json.dump(result,f)
