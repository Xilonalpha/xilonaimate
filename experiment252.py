from collections import Counter
import json
from pathlib import Path
F=11
c=Counter()
def check(w,e):
 c['graphs']+=1
 for b in range(10):
  c['patterns']+=1
  h=[1]; s=0; U=[1<<24]; Q=1<<24
  for i,(j,k) in enumerate(e):
   large=i in (b,10)
   s+=not large
   v=h[j]+h[k]
   if large and j==k==0: break
   den=4 if large else 2
   num=2*(U[j]+U[k])
   u=min(2*Q,(num+den-1)//den)
   if not large:
    u=min(u,max(U[j],U[k])+(min(U[j],U[k])+1)//2)
   if large and j==k:
    u=min(u,U[j])
   if large and j!=k:
    unequal=max(U[j]+(U[k]+1)//2,U[k]+(U[j]+1)//2)
    if unequal<2*Q:
     c["forced_equal_levels"]+=1
    else:
     c["unequal_levels_not_excluded"]+=1
   if u<Q: break
   # A large step requires at least one operand at the previous top level.
   # If both are at that level, their leading bits overlap.
   # Otherwise the smaller operand is at most half its normalized bound.
   if large:
    v-=1
    if j==k: v=max(h[j],2*h[j]-2)
   # For identical source and equal shifts the weight is unchanged;
   # distinct shifts obey the sum bound. Mantissa bound above covers both.
   if s<=8:v=min(v,2**s)
   # A normalized number with at most v bits is <= 2-2**(1-v).
   if v<1: break
   if v<=25:u=min(u,2*Q-(Q>>(v-1)))
   U.append(u)
   h.append(v)
  c['surviving_patterns' if len(h)==12 and h[-1]>=513 else 'excluded_patterns']+=1

def dfs(w,e,used):
 i=len(e)
 if max(w)*2**(F-i)<513:return
 if i==F:
  if used==(1<<F)-1 and w[-1]>=513:check(w,e)
  return
 if i+1-used.bit_count()>2*(F-i):return
 for j in range(i+1):
  for k in range(j+1):
   v=w[j]+w[k]
   if max(max(w),v)*2**(F-i-1)>=513:dfs(w+[v],e+[(j,k)],used|(1<<j)|(1<<k))
if __name__=='__main__':
 dfs([1],[],0)
 print(dict(c));Path(__file__).with_name('results252.json').write_text(json.dumps(dict(c),indent=2))
