"""Combine preserved-boundary prefix and terminal permutations on the active register."""
import argparse,json,sys,lzma
from pathlib import Path
import subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_historical_terminal_order'))
from order_wave import suffix,terminal_modules
from symmetry import canonical_domain
from reconcile import active_files,readjson
from priority_wave import TARGETS,need,pack,digest
from check_head import check
import check_head
from mass import head_line
from xilon_checkpoint_core import flat_box

def models(g,j):
    n=len(g);B,T=terminal_modules(g,j)
    if not (len(B)>=2 and B[-1]==n-1 and T):B=suffix(g,j);T=()
    if len(B)<2:B=()
    moved=set(B)|{x for pair in T for x in pair}
    D=[(c,b) for c,b in canonical_domain(g,j) if not any(c[i] for i in moved)]
    D.extend((tuple(-int(x==i) for x in range(n)),-1) for i in sorted(moved))
    D.extend((tuple(int(x==b)-int(x==a) for x in range(n)),0) for a,b in tuple(zip(B,B[1:]))+T)
    return D

def scope():
    _,ids,_=active_files()
    return {i:(tuple(map(tuple,json.loads(i.rsplit(':',1)[0]))),int(i.rsplit(':',1)[1])+1)
            for i in sorted(ids-set(TARGETS))}

def main(a):
    S=scope()
    # Verified comparison bounds from the recovered-wave receipt are used only to order jobs.
    U=readjson(ROOT/'xilon_proof_engine/cumulative/receipt.json')['upper_by_id']
    best='[[0,0],[1,1],[2,2],[3,3],[4,4],[5,5],[6,6],[7,7],[8,2],[8,8],[10,9]]:9'
    Q=sorted(S,key=lambda i:(i!=best,U[i],i))
    if a.best: Q=[best]
    with subprocess.Popen([str(a.binary),str(a.nodes),'0','rise-frontier-long'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        for i,k in enumerate(Q):
            if i%a.shards!=a.shard:continue
            g,j=S[k];n=len(g);D=models(g,j)
            p.stdin.write(head_line(g,j,n,D).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            r=json.loads(p.stdout.readline());r.update(id=k,rank=i,profile='combined-orders',long_prefix=True)
            print(pack(r),flush=True)
        p.stdin.close()
        if p.wait():raise ValueError('active producer failed')
def freeze(a):
    S=scope();seen=set();C=Counter();a.out.mkdir(exist_ok=True)
    from contextlib import ExitStack
    with ExitStack() as st:
        handles=[st.enter_context(lzma.open(a.out/f'pack-{k:02}.xz','wt',preset=3)) for k in range(8)]
        for p in a.raw:
            for l in p.open():
                r=json.loads(l);i=r['id']
                need(i in S and i not in seen and r['profile']=='combined-orders','wrong active screen scope')
                seen.add(i);C[r['status']]+=1
                if r['status']=='closed':handles[len(seen)%8].write(pack(r)+'\n')
    need(seen==S.keys(),'incomplete active screen')
    return dict(attempted=len(seen),statuses=dict(C))

def replay_one(p,S):
    ids=set();C=Counter()
    for line in lzma.open(p,'rt'):
        r=json.loads(line);i=r['id']
        need(i in S and i not in ids and r['status']=='closed' and r['profile']=='combined-orders','wrong active candidate')
        g,j=S[i];D=models(g,j);check_head.HEAD_PREFIX_LIMIT=80
        v=check(g,j,len(g),r['proof'],raw=D,threshold=512)
        need(sum(v.values())==r['nodes'],'wrong exact number of nodes')
        ids.add(i);C.update(v)
    return ids,dict(C),digest(p.read_bytes())

def verify(files):
    S=scope();I=set();C=Counter();H=[]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for fut in [ex.submit(replay_one,p,S) for p in files]:
            i,v,h=fut.result();need(not I&i,'duplicate proof')
            I.update(i);C.update(v);H.append(h)
    return dict(schema='xilon.73.family-orders.v1',attempts=len(S),certified=len(I),verified_ids=sorted(I),
                nodes=sum(C.values()),node_types=dict(C),archives=H)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    if len(sys.argv)>1 and sys.argv[1] in ('freeze','verify'):
        m=sys.argv[1]
        if m=='freeze':p.add_argument('out',type=Path);p.add_argument('raw',nargs='+',type=Path)
        else:p.add_argument('packs',nargs='+',type=Path)
        a=p.parse_args(sys.argv[2:])
        print(json.dumps(freeze(a) if m=='freeze' else verify(a.packs),indent=2,sort_keys=True))
    else:
        p.add_argument('binary',type=Path)
        p.add_argument('--nodes',type=int,default=30000);p.add_argument('--shards',type=int,default=1);p.add_argument('--shard',type=int,default=0)
        p.add_argument('--best',action='store_true');main(p.parse_args())
