"""Produce exact proofs using affine copy projection and borrowed-window order."""
import argparse,json,subprocess
from collections import Counter
from multiprocessing import Pool
from scope19 import ROOT,WORK,inputs,key
from screen15 import head_line,flat_box
from sum_copy19 import project
from cycle_copy19 import domain as cycle_domain
from borrow_window19 import plans,placements,domain
from hybrid_order import blocks

def worker(job):
    ix,K,budget,mode,mixed=job
    exe=ROOT/'xilon_active_balanced/work/copy-grid'
    dst=WORK/f'{mode}-{budget}-{ix:02}.jsonl'
    with subprocess.Popen([str(exe),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,dst.open('w') as f:
        for g,j,w,m in K:
            n=len(g);G=project(g,j) if mode=='sum-copy' else cycle_domain(g,j) if mode=='cycle-copy' else domain(g,j,w,mixed=mixed)
            p.stdin.write(head_line(g,j,n,G).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            R=dict(head=g,first=j,status='closed',profile=mode,proof=q['proof'],nodes=q['nodes'])
            if w is not None:R['window']=w;R['mixed']=mixed
            if m is not None:R['multiplicity']=m
            f.write(json.dumps(R,separators=(',',':'))+'\n');f.flush()
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=3000);a.add_argument('--workers',type=int,default=5);a.add_argument('--limit',type=int,default=1800);a.add_argument('--offset',type=int,default=0);a.add_argument('--mixed',action='store_true');a.add_argument('--mode',choices=('sum-copy','borrow-cell','cycle-copy'),required=True);o=a.parse_args()
    I,*_=inputs()
    if o.mode in ('sum-copy','cycle-copy'):
        Q=[(g,j,None,m) for (g,j),m in sorted(I.items(),key=lambda z:(len(z[0][0])!=8,-z[1],len(z[0][0]),z[0]))]
    else:
        W=Counter()
        for (g,j),m in I.items():
            for w in plans(g,j):
                J=placements(g,j,w)
                for k in J:
                    if o.mixed:
                        T,P=blocks(g,k)
                        if not any(t+1<w[0] or t>=w[1] for t in (*T,*P)):continue
                    W[g,k,tuple(w)]+=max(1,12*m//len(J))
        Q=[(g,j,list(w),None) for g,j,w in sorted(W,key=lambda z:(-W[z],len(z[0]),-(z[2][1]-z[2][0]),z))]
    Q=Q[o.offset:o.offset+o.limit];print(dict(heads=len(Q)),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,Q[i::o.workers],o.nodes,o.mode,o.mixed) for i in range(o.workers)])
