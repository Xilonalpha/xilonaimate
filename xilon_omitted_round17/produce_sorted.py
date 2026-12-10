"""Generate exact leaves inside a canonical pure-run cell."""
import argparse,json,subprocess
from collections import Counter
from multiprocessing import Pool
from pathlib import Path
from scope17 import ROOT,WORK,inputs
from ordered_window17 import plans,placements,domain
from screen15 import head_line,flat_box

def worker(job):
    ix,K,budget=job
    exe=ROOT/'xilon_active_balanced/work/copy-grid'
    with subprocess.Popen([str(exe),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,(WORK/f'sorted-{budget}-{ix:02}.jsonl').open('w') as f:
        for g,j,s in K:
            n=len(g);D=domain(g,j,list(s))
            p.stdin.write(head_line(g,j,n,D).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            r=dict(head=g,first=j,status='closed',profile='sorted-cell',sort=list(s),proof=q['proof'],nodes=q['nodes'])
            f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush()
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=1500);a.add_argument('--workers',type=int,default=4);a.add_argument('--limit',type=int,default=1800);a.add_argument('--plan',type=Path);o=a.parse_args()
    W=Counter()
    if o.plan:
        for g,j,s,m in json.loads(o.plan.read_bytes()):W[tuple(map(tuple,g)),j,tuple(s)]+=m
    else:
        I,*_=inputs()
        for (g,j),m in I.items():
            B=sorted((len(placements(g,j,s)),s) for s in plans(g,j))
            if not B:continue
            u=B[0][0]
            for w,s in B:
                if w>min(4,u+1):continue
                for j0 in placements(g,j,s):W[g,j0,tuple(s)]+=max(1,8*m//w)
    Q=sorted(W,key=lambda z:(-W[z],len(z[0]),-(z[2][1]-z[2][0]),z))[:o.limit]
    print(dict(cells=len(Q)),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,Q[i::o.workers],o.nodes) for i in range(o.workers)])
