import experiment252 as old
from collections import Counter
from pathlib import Path
import json
c=Counter(); hist=Counter(); Q=1<<24

def check(w,e):
 c['graphs']+=1
 h=[1]; U=[Q]; s=0
 for i,(j,k) in enumerate(e):
  large=i in (1,10); s+=not large
  v=h[j]+h[k]
  if large: v=max(h[j],2*h[j]-2) if j==k else v-1
  if s<=8:v=min(v,2**s)
  if i==1:v=min(v,2)
  u=min(2*Q,(U[j]+U[k]+1)//2) if large else min(2*Q,max(U[j],U[k])+(min(U[j],U[k])+1)//2)
  if large and j==k: u=min(u,(3*U[j]+3)//4)
  if i==1:u=min(u,5*Q//4)
  if u<Q: return
  if 1<=v<=25:u=min(u,2*Q-(Q>>(v-1)))
  if i<10:v=min(v,512)
  h.append(v); U.append(u)
 if h[-1]<513:return
 c['baseline_survivors']+=1
 j,k=e[-1]
 if j!=k:return
 c['same_source']+=1
 # d>=1; weight gives finite upper bound; mantissa threshold increases with d.
 # d=0 is excluded by minimal counterexample: every earlier value has weight <=512.
 feasible=[d for d in range(1,2*h[j]-514+1) if U[j]*((1<<d)+1)>=Q*(1<<(d+1))]
 hist[str(len(feasible))]+=1
 if not feasible:c['excluded_same_source']+=1
 else:c['remaining_same_source']+=1
old.check=check;old.dfs([1],[],0)
r=dict(c);r['excluded_same_source']=c['excluded_same_source'];r['feasible_distance_count_histogram']=dict(hist)
print(r);Path(__file__).with_name('results264.json').write_text(json.dumps(r,indent=2))
