"""Produce exact contextual certificates on descending terminal prefixes."""
import argparse,json,subprocess
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from scope18 import ROOT,WORK,inputs,key
from screen15 import head_line,flat_box
from early_terminal18 import pure_start,label_options,domain

def worker(job):
    ix,K,budget=job
    exe=ROOT/'xilon_active_balanced/work/copy-grid'
    dst=WORK/f'descending-{budget}-{ix:02}.jsonl'
    with subprocess.Popen([str(exe),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,dst.open('w') as f:
        for g,j,a in K:
            n=len(g);D=domain(g,j,a)
            p.stdin.write(head_line(g,j,n,D).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            r=dict(head=g,first=j,status='closed',profile='descending-cell',start=a,proof=q['proof'],nodes=q['nodes'])
            f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    import lzma
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=2000);a.add_argument('--limit',type=int,default=1000);a.add_argument('--workers',type=int,default=6);a.add_argument('--plan',type=Path);o=a.parse_args()
    I,*_=inputs();W=Counter()
    if o.plan:
        for g,j,a,m in json.loads(o.plan.read_bytes()):W[tuple(map(tuple,g)),j,a]+=m
    else:
        with lzma.open(WORK/'wide-verified.xz','rt') as f:E={key(json.loads(l)) for l in f}
        for (g,j),m in I.items():
            n=len(g)
            if (g,j) in E:continue
            for a in range(max(pure_start(g),n-4),n-1):
                Q=label_options(g,j,a)
                for t,k in Q:
                    if len(t)>a+1:W[t,k,a]+=max(1,12*m//len(Q))
    Q=sorted(W,key=lambda z:(-W[z],len(z[0]),z))[:o.limit]
    print(dict(cells=len(Q)),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,Q[i::o.workers],o.nodes) for i in range(o.workers)])
