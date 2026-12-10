"""Exact proofs in common-minor canonical cells."""
import argparse,json,lzma,subprocess
from collections import Counter
from multiprocessing import Pool
from scope18 import ROOT,WORK,inputs,key
from screen15 import head_line,flat_box
from shared_copy18 import options,targets,domain,pure_start

def worker(job):
    ix,K,budget=job
    exe=ROOT/'xilon_active_balanced/work/copy-grid'
    dst=WORK/f'common-copy-{budget}-{ix:02}.jsonl'
    with subprocess.Popen([str(exe),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,dst.open('w') as f:
        for g,j,a,c,M in K:
            n=len(g);D=domain(g,j,[a,c],M)
            p.stdin.write(head_line(g,j,n,D).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            r=dict(head=g,first=j,status='closed',profile='shared-copy-cell',window=[a,c],mixed=M,proof=q['proof'],nodes=q['nodes'])
            f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=3000);a.add_argument('--limit',type=int,default=1800);a.add_argument('--workers',type=int,default=6);a.add_argument('--only-mixed',action='store_true');o=a.parse_args()
    I,*_=inputs();W=Counter();H=set()
    with lzma.open(WORK/'wide-verified.xz','rt') as f:E={key(json.loads(l)) for l in f}
    for (g,j),m in I.items():
        n=len(g)
        if (g,j) in E:continue
        for a,c in options(g):
            Q=targets(g,j,[a,c]);H.add((g,j))
            for t,k in Q:
                r=len(t);e=min(c,r);put=max(1,12*m//len(Q))
                b=pure_start(t)
                if e<=b and k<=b<=r-2:W[t,k,a,e,True]+=put
                if not o.only_mixed:W[t,k,a,e,False]+=put
    Q=sorted(W,key=lambda z:(-W[z],len(z[0]),not z[-1],z))[:o.limit]
    print(dict(cells=len(Q),target_heads=len(H),cases=sum(I[k] for k in H)),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,Q[i::o.workers],o.nodes) for i in range(o.workers)])
