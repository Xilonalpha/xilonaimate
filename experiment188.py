from fractions import Fraction as Q
from itertools import combinations
from collections import Counter
import json
# Full normalized product: two trinomials and six binomials.
# Distinct positive gaps necessary: a repeated gap in two factors
# loses >=1 of at most 9 terms, amplified to >=64 losses.
counts=Counter(); unresolved=[]
def check(fs):
    # Exact partial subproduct loss, amplified by full complement.
    active=[(f,3 if i<2 else 2) for i,f in enumerate(fs) if f]
    for r in range(1,len(active)+1):
        for subset in combinations(active,r):
            es=[0]; full=1
            for f,m in subset:
                es=[a+b for a in es for b in (0,*f)]; full*=m
            E=max(es); w=sum(1<<(E-e) for e in es).bit_count()
            if (len(es)-w)*(576//full)>=64:return False
    return True
def dfs(fs,last,P):
    counts['nodes']+=1
    if not check(fs):counts['loss']+=1;return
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
            dfs(tuple(new),g,P*(old+Q(1,2**g))/old)
        g+=1
if __name__=='__main__':
    dfs(((),)*8,0,Q(1))
    result={'counts':dict(counts),'unresolved':unresolved}
    print(counts)
    with open('/mnt/data/xilonai/results188.json','w') as f:json.dump(result,f)
