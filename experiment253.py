import experiment252 as old
from collections import Counter
from pathlib import Path
import json
c=Counter()
def check(w,e):
 c['graphs']+=1
 for b in range(10):
  c['patterns']+=1
  h=[1]; s=0
  for i,(j,k) in enumerate(e):
   large=i in (b,10); s+=not large
   v=h[j]+h[k]
   if large:
    v-=1
    if j==k:v=max(h[j],2*h[j]-2)
   if s<=8:v=min(v,2**s)
   h.append(v)
  c['surviving_patterns' if h[-1]>=513 else 'excluded_patterns']+=1
  if h[-1]>=513:c['surviving_b_'+str(b)]+=1
if __name__=='__main__':
 old.check=check;old.dfs([1],[],0)
 print(dict(c));Path(__file__).with_name('results253.json').write_text(json.dumps(dict(c),indent=2))
