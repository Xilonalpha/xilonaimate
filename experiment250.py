import json
from pathlib import Path
N=2047
stats={}
for a in range(1,N+1):
 for b in range(1,a+1):
  L=a.bit_length()
  if (a+b).bit_length()<=L: continue
  d=L-b.bit_length()
  c=a.bit_count()+b.bit_count()-(a+b).bit_count()
  assert c>=d+1,(a,b,d,c)
  s=stats.setdefault(d,{'pairs':0,'equality':0,'minimum_carries':c})
  s['pairs']+=1;s['equality']+=c==d+1;s['minimum_carries']=min(s['minimum_carries'],c)
r={'max_operand':N,'all_pairs':N*(N+1)//2,'overflow_pairs':sum(s['pairs'] for s in stats.values()),'violations':0,'by_gap':stats}
Path(__file__).with_name('results250.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))
