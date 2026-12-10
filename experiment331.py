import json
from pathlib import Path
p=Path(__file__).parent
rows=json.loads((p/'results330.json').read_text())['rows']
# Universal prefix-independent lower bound on overflow, from the table.
valid=[r for r in rows if not r.get('impossible')]
print('minimum',min(r['certified_bound'] for r in valid))
# Independently audit witness arithmetic and prefix membership.
for r in valid:
 a,b=r['a'],r['b']; assert a.bit_count()*b.bit_count()-(a*b).bit_count()==r['certified_bound']
 assert a*b>=1<<(a.bit_length()+b.bit_length()-1)
 def prefix(n):return format(n,'b').ljust(4,'0')[:4]
 assert sorted([prefix(a),prefix(b)])==sorted(r['key'].split('/'))
# Necessary loss for any overflow with factors of bounded mantissa.
# Bounds are expressed as exclusive upper endpoints in units of 1/8.
mat={tuple(sorted(int(x,2) for x in r['key'].split('/'))):r.get('certified_bound') for r in rows}
res=[]
for u in range(9,17):
 for v in range(u,17):
  vals=[mat[a,b] for a in range(8,u) for b in range(a,16) if b<v and mat[a,b] is not None]
  res.append(dict(upper_a=u,upper_b=v,loss=min(vals) if vals else None))
# Correct orientation: a may be greater than b, but smaller upper bound can be assigned smaller prefix.
result=dict(witnesses=len(valid),global_min=min(r['certified_bound'] for r in valid),mantissa_bounds=res,impossible=sum(r['loss'] is None for r in res),stronger=sum(r['loss'] is not None and r['loss']>2 for r in res))
(p/'results331.json').write_text(json.dumps(result,indent=2));print({k:v for k,v in result.items() if k!='mantissa_bounds'})
