"""Use exact linear contradiction certificates on saved proof frontiers."""
import argparse,json,lzma
from pathlib import Path
from fractions import Fraction
from concurrent.futures import ProcessPoolExecutor
from screen14 import ROOT,WORK,dmodel,phase_wave,check_head
from linear_replay import activate_linear
from linear_box import propose
from scope14 import inputs,key
from xilon_checkpoint_core import graft

def pending(p):
    x=p[1]
    return 1 if x=='pending' else pending(x[3])+pending(x[4]) if isinstance(x,list) and x[0]=='split' else 0
def work(args):
    p,m,limit=args;q=json.loads(lzma.decompress(p.read_bytes()));g,j=key(q);h=len(g)
    activate_linear();check_head.HEAD_PREFIX_LIMIT=80
    D=dmodel(g,j,q['profile'])
    if dict(D)!=dict(dmodel(g,j,q['profile'],True)):raise ValueError('bad scope')
    F={};V=phase_wave.check(g,j,h,q['proof'],raw=D,threshold=1<<(h-2),frontier=F);count=len(F)
    hits=0
    for k,(L,H) in sorted(F.items(),key=lambda z:(len(z[0]),z[0]))[:limit]:
        t=propose(g,j,L,H)
        if t:graft(q['proof'],k,[[],t]);hits+=1
    if not hits:return None,count,0,m
    E={};V=phase_wave.check(g,j,h,q['proof'],raw=D,threshold=1<<(h-2),frontier=E)
    if len(E)!=count-hits:raise ValueError('closed leaf count differs')
    q.update(linear=True,status='partial' if E else 'closed',multiplicity=m,pending=len(E),nodes=sum(V.values()))
    T=WORK/'linear-frontiers';T.mkdir(exist_ok=True)
    (T/p.name).write_bytes(lzma.compress(json.dumps(q,separators=(',',':')).encode(),preset=3))
    return q if not E else None,count,hits,m

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--limit',type=int,default=80);a.add_argument('--leaves',type=int,default=40);a.add_argument('--workers',type=int,default=3);o=a.parse_args()
    I,_,_,_=inputs()
    A=[]
    for p in (ROOT/'xilon_omitted_round13/work/priority-frontiers').glob('*.xz'):
        q=json.loads(lzma.decompress(p.read_bytes()));k=key(q)
        if k not in I or q['status']!='partial':continue
        n=q.get('pending')
        if n is None:n=pending(q['proof'])
        if n>0:A.append((Fraction(n,I[k]),p,I[k],o.leaves))
    A.sort();out=WORK/'linear-closed.jsonl'
    with ProcessPoolExecutor(max_workers=o.workers) as e,out.open('w') as f:
        for q,n,h,m in e.map(work,[x[1:] for x in A[:o.limit]]):
            print(m,n,h,bool(q),flush=True)
            if q:f.write(json.dumps(q,separators=(',',':'))+'\n');f.flush()
