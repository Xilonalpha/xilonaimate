import json
from pathlib import Path
p=Path(__file__).parent
cases=json.loads((p/'results318.json').read_text())['fixed_cases']
old=json.loads((p/'results337.json').read_text())
# Necessary constraints only; exact offsets for fixed losses.
def feasible(cs):
 d=[0]*23
 for _ in range(23):
  changed=False
  for x,y,c in cs:
   if d[x]>d[y]+c:d[x]=d[y]+c;changed=True
  if not changed:return True
 return False
out=[]
for case in cases:
 base=[]
 for i in range(11):
  delta=int(i in (case['b'],10));base.extend([(2*i,2*i+1,0),(2*i+2,2*i+1,delta),(2*i+1,2*i+2,-delta)])
 states=[base]
 for i,((j,k),c) in enumerate(zip(case['edges'],case['loss']),1):
  nxt=[]
  for cs in states:
   for d,e in ([(0,None),(None,0)] if c==0 else [(1,1)] if c==1 else [(1,1),(1,2),(2,1)]):
    if j==k and d==e and case['weights'][j]>c:continue
    extra=[]
    for a,t in ((j,d),(k,e)):
     extra.append((2*a,2*i,-(1 if t is None else t)))
     if t is not None:extra.append((2*i,2*a+1,t))
    if feasible(cs+extra):nxt.append(cs+extra)
  states=nxt
 out.append(dict(edges=case['edges'],b=case['b'],excluded=not states))
key=lambda x:(tuple(map(tuple,x['edges'])),x['b'])
a={key(x) for x in out if x['excluded']};b={key(x) for x in old['rejected']}
r=dict(fixed=len(cases),fixed_excluded=len(a),previous_excluded=len(b),intersection=len(a&b),union=len(a|b),additional=len(a-b),details=out)
(p/'results338.json').write_text(json.dumps(r,indent=2));print({k:v for k,v in r.items() if k!='details'})
