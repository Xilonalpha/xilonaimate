"""Try proof-weighted canonical terminal run representatives."""
import argparse,json,lzma,subprocess
from pathlib import Path
from multiprocessing import Pool
from scope16 import inputs,ROOT,WORK,key
from screen15 import head_line,flat_box
from terminal import start,domain,has_mixed

def worker(job):
    ix,plans,node,engine,mixed=job
    label='terminal-order-mixed' if mixed else 'terminal-order'
    bin=ROOT/'xilon_active_balanced'/ 'work'/engine
    dst=WORK/f'{label}-{engine}-{node}-{ix:02}.jsonl'
    with subprocess.Popen([str(bin),str(node),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,dst.open('w') as f:
        for g,j,m in plans:
            n=len(g);d=domain(g,j,mixed=mixed)
            p.stdin.write(head_line(g,j,n,d).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            rec=dict(head=g,first=j,multiplicity=m,status='closed',profile=label,proof=q['proof'],nodes=q['nodes'])
            f.write(json.dumps(rec,separators=(',',':'))+'\n');f.flush()
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=2000);a.add_argument('--limit',type=int,default=3000);a.add_argument('--workers',type=int,default=6);a.add_argument('--engine',default='copy-grid');a.add_argument('--mixed',action='store_true');a.add_argument('--exclude',type=Path,nargs='*',default=[]);o=a.parse_args()
    I,*_=inputs()
    E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    S=sorted(((g,j,m) for (g,j),m in I.items() if (g,j) not in E and j<=start(g)<=len(g)-2 and (not o.mixed or has_mixed(g,j))),key=lambda q:(-q[2],start(q[0])-len(q[0]),q[1],q[0]))[:o.limit]
    print(dict(heads=len(S),cases=sum(t[2] for t in S)),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,S[i::o.workers],o.nodes,o.engine,o.mixed) for i in range(o.workers)])
