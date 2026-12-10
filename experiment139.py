from fractions import Fraction as F
from math import prod
from collections import Counter
from pathlib import Path
import json

def solve(T,D):
 S=sum(T); Q0=prod(1+2**k for k in T); f0=F(Q0,2**S); shift=max(0,D-S); X=Q0<<shift; Y=X+(1<<(S-D+shift)); counts=Counter(); unresolved=[]
 def visit(P,b,lo):
  counts['nodes']+=1
  n=5-len(P); m=n+(b is None); p=prod(1+2**k for k in P); fp=F(p,2**sum(P)); fq=f0*(1+F(1,2**b)) if b is not None else f0
  A=fp*fq; G=A+fp*F(1,2**D)
  if A>=2: counts['premature']+=1;return
  W=((p*X).bit_count()+(p*Y).bit_count()) if b is None else (p*(X+(Y<<b))).bit_count()
  if W*2**n<=512:counts['hamming']+=1;return
  if not m:
   if G>=2:unresolved.append([P,b,lo,'complete'])
   else:counts['no_crossing']+=1
   return
  if G>=2:unresolved.append([P,b,lo,'infinite_tail']);return
  k=lo
  while G*prod(1+F(1,2**j) for j in range(k,k+m))>=2:
   if k not in T:
    if n:visit(P+(k,),b,k+1)
    if b is None:visit(P,k,k+1)
   k+=1
  counts['tail_excluded']+=1
 visit((),None,1)
 return dict(T=T,D=D,counts=dict(counts),unresolved=unresolved)

from itertools import combinations
r=[solve(T,D) for T in combinations(range(1,30),3) if sum(T)<30 for D in range(sum(T)+1,31)]
summary=dict(total=len(r),excluded=sum(not x['unresolved'] for x in r),remaining=sum(bool(x['unresolved']) for x in r),nodes=sum(x['counts']['nodes'] for x in r),unresolved=[x for x in r if x['unresolved']])
Path(__file__).with_name('results139.json').write_text(json.dumps(summary,indent=2));print({k:v for k,v in summary.items() if k!='unresolved'})
