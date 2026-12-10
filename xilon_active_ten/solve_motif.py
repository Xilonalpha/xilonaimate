"""Certified small-factor frontier with symbolic unbounded tails."""
import argparse,hashlib,json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'xilon_active_complement'))
import round14
from round20 import prepare
from propose import front
from core_wave import models
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from order_guard import guards
from relation_kernel import cases
from motif import anchor,geometry
from distinct_motif import leaf as distinct
from coupled_motif import leaf as coupled
from canonical_motif import leaf as canonical
import check_head

def engine(g,j,D,budget,L,H,policy=0):
 n=len(g);V=0;Open=0;C=0
 phase=((j-1,1,False),(j,1,True),(n-1,2,False),(n,2,True))
 sparse=[(tuple((k,c) for k,c in enumerate(row) if c),b) for row,b in D]
 _,_,u=geometry(g)
 def one(lo,hi):
    nonlocal V,Open,C
    V+=1
    if V>budget:Open+=1;return [[],'pending']
    tr=[]
    def finish(t):return [tr,t]
    # Trace format and its individual row checks are inherited from HEAD.
    for loops in range(n):
        change=False
        for ri,(row,b) in enumerate(sparse):
            for i,c in row:
                if c not in (-1,1):continue
                l=0
                for a,d in row:
                    if a==i:continue
                    y=lo[a] if d>0 else hi[a]
                    if y is None:break
                    l+=d*y
                else:
                    if c>0:
                        t=b-l
                        if hi[i] is None or t<hi[i]:
                            hi[i]=t;change=True;tr.append([1,i,t,0,ri])
                    else:
                        t=l-b
                        if t>lo[i]:
                            lo[i]=t;change=True;tr.append([0,i,t,0,ri])
                    if hi[i] is not None and hi[i]<lo[i]:return finish('empty')
        if not change:break
    for z,(node,h,want) in enumerate(phase):
        a=lo if want else hi
        if sum(x for x in a if x is not None)>10000:continue
        s=check_head.compare(g,node,a,h)
        if s<0 if want else s>=0:return finish(['phase',z])
    if distinct(g,D,lo,hi,512,['distinct-motif']):
        C+=1;return finish(['distinct-motif'])
    if (V==1 or V%8==0) and canonical(g,D,lo,hi,512,['canonical-motif']):
        C+=1;return finish(['canonical-motif'])
    if V%4==0 and coupled(g,D,lo,hi,512,['distinct-coupled']):
        C+=1;return finish(['distinct-coupled'])
    w=check_head.carry(g,j,lo,hi)
    if min(w)<=0 or w[-1]<=512:return finish('carry')
    if sum(lo)<500 and V%2==0:
        w=check_head.coupled_prefix(g,j,n,lo,hi,check_head.polys(g),rise=True)
        if min(w)<=0 or w[-1]<=512:return finish('rise-prefix')
    ix=[i for i in range(n) if lo[i]!=hi[i]]
    if not ix or min(lo[i] for i in ix)>150:
        Open+=1;return finish('pending')
    i=min(ix,key=lambda i:(lo[i],0 if u-2<=i<=u else 1,abs(u-i),i))
    h=hi[:];l=lo[:];v=lo[i]
    if policy and u-1 in ix and (hi[u-1] is None or hi[u-1]>lo[u-1]+4):
        x=u-1
        b=(1<<len((*range(geometry(g)[0]),*range(u+2,n))))-3
        i=x;v=(max(lo[x],b) if hi[x] is None else (lo[x]+hi[x])//2)
    elif policy and i!=u-1 and v>=10 and (hi[i] is None or hi[i]>v+5):
        v=(v+(hi[i] if hi[i] is not None else (1<<v.bit_length()))-1)//2
    h[i]=v;l[i]=v+1
    a=one(lo[:],h);b=one(l,hi[:])
    return finish(['split',i,v,a,b])
 return one(list(L),list(H)),V,Open,C

def run(job):
 i,budget=job
 h=hashlib.sha256(i.encode()).hexdigest();p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];D=models(g,j);n=len(g)
 A=anchor(g)
 if A is None:return
 u,m,s=A;hits=0;O=Path(__file__).parent/'work'
 for r in z['grafts']:
    for k,L,H in list(front(r)):
        if not L[u+1]==H[u+1]==0:continue
        B=list(guards(g,L))
        if not B:continue
        v,row=B[0]
        if v!=u or row[1]!=0:continue
        N=cases(n,u-1,u,0)
        t=['motif-collision',m,s]
        T,V,U,C=engine(g,j,[*D,row,*N[2]],budget,L,H)
        print(h,r['path'],k,V,U,C,flush=True)
        if U:
            (O/(h+'.strict')).write_text(json.dumps(dict(id=i,path=r['path'],key=k,lo=L,hi=H,root=T,open=U),separators=(',',':'))+'\n')
            continue
        T=[[],['rel-cover',u-1,u,0,[[[],'diff-cycle'],[[],t],T]]]
        graft(r['proof'],k,[[],['chrono-order',u,0,T]]);hits+=1;z['pending']-=1
        (O/(h+'.dist')).write_text(json.dumps(z,separators=(',',':'))+'\n')
 print('done',h,hits,z['pending'],flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=30000)
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,[(i,o.nodes) for i in S]))
