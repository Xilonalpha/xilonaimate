import json, os, argparse
from collections import Counter
from fractions import Fraction as Q
from pathlib import Path
from experiment189 import check
p=argparse.ArgumentParser();p.add_argument('--budget',type=int,default=10000);p.add_argument('--state',default=str(Path(__file__).with_name('results190.json')));a=p.parse_args()
path=Path(a.state)
if path.exists():
 d=json.loads(path.read_text()); stack=d['pending']; counts=Counter(d['counts']); unresolved=d['unresolved']
else: stack=[['node',[[] for _ in range(8)],0,1,1,None]];counts=Counter();unresolved=[]
for _ in range(a.budget):
 if not stack:break
 kind,fs,g,num,den,changed=stack.pop();fs=tuple(map(tuple,fs));P=Q(num,den)
 if kind=='node':
  counts['nodes']+=1
  if changed is not None and not check(fs,changed):counts['loss']+=1;continue
  if P>=2:counts['unresolved']+=1;unresolved.append([fs,num,den]);continue
  if sum(map(len,fs))==10:counts['magnitude']+=1;continue
  stack.append(['gap',fs,g+1,num,den,None]);continue
 if g>1 and P<2*(1-Q(1,2**(g-1))):counts['tail']+=1;continue
 stack.append(['gap',fs,g+1,num,den,None]);seen=set()
 for i,f in enumerate(fs):
  cap=2 if i<2 else 1
  if len(f)==cap or (cap,f) in seen:continue
  seen.add((cap,f));old=1+sum((Q(1,2**e) for e in f),Q(0));new=list(fs);new[i]=f+(g,);v=P*(old+Q(1,2**g))/old
  stack.append(['node',new,g,v.numerator,v.denominator,i])
d={'counts':dict(counts),'pending':stack,'unresolved':unresolved,'complete':not stack};tmp=path.with_suffix('.tmp');tmp.write_text(json.dumps(d));os.replace(tmp,path);print(dict(counts),'pending',len(stack),'complete',not stack)
