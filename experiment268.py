import experiment252 as base
from itertools import combinations
from collections import Counter
import json
from pathlib import Path
patterns=list(combinations(range(1,11),2))
c=Counter(); survivors=Counter()
def check(w,e):
 c['graphs']+=1
 for large_positions in patterns:
  c['patterns']+=1
  h=[1]; s=0
  for i,(j,k) in enumerate(e):
   large=i in large_positions
   s+=not large
   v=h[j]+h[k]
   if large:
    v-=1
    if j==k: v=max(h[j],2*h[j]-2)
   if s<=8: v=min(v,2**s)
   if i<10: v=min(v,512)
   h.append(v)
  if h[-1]>=513:
   survivors[large_positions]+=1
   c['survivors_final_large' if 10 in large_positions else 'survivors_final_small']+=1
base.check=check
base.dfs([1],[],0)
r=dict(c);r['survivors']=sum(survivors.values());r['excluded']=r['patterns']-r['survivors'];r['by_positions']={str(p):survivors[p] for p in patterns}
Path(__file__).with_name('results268.json').write_text(json.dumps(r,indent=2));print(r)
