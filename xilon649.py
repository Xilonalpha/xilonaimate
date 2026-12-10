import json,collections,itertools
from pathlib import Path
p=Path('/mnt/data'); rows=json.loads((p/'xilon647.json').read_text())['rows']; counts=collections.Counter(); out=[]
for row in rows:
 r=row['common_factor_count']; H=row['residual_weight']; t=min(r,H.bit_length()-1)
 loss=(2**r+H-1)//H
 assert H*(2**r-loss)<=512<H*(2**r-loss+1)
 assert H*(2**r-2**(r-t))<=512
 counts[r,H,t,loss]+=1
 out.append(dict(row,max_forbidden_relation_support=t))
checks=0
for r in range(2,7):
 for ds in itertools.combinations_with_replacement(range(1,9),r):
  sums=[sum(d for d,b in zip(ds,bits) if b) for bits in itertools.product((0,1),repeat=r)]
  D=sum(1<<s for s in sums); H=2**(9-r)+1
  for t in range(2,min(r,H.bit_length()-1)+1):
   for inds in itertools.combinations(range(r),t):
    ss=[sum(ds[i] for i,b in zip(inds,bits) if b) for bits in itertools.product((0,1),repeat=t)]
    if len(set(ss))<len(ss):
     assert D.bit_count()<=2**r-2**(r-t)
     assert H*D.bit_count()<=512
    checks+=1
result=dict(classes=[dict(r=r,H=H,t=t,loss=loss,graphs=n) for (r,H,t,loss),n in sorted(counts.items())],checks=checks,new_exclusions=0,rows=out)
(p/'xilon649.json').write_text(json.dumps(result,indent=2));print(result['classes'],checks)
