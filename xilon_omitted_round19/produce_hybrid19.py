"""Try both exact affine-box canonical orientations on open heads."""
import argparse,json,subprocess
from multiprocessing import Pool
from scope19 import ROOT,WORK,inputs
from screen15 import head_line,flat_box
from hybrid_copy19 import domain
from hybrid_order import blocks

def worker(job):
    ix,K,budget=job
    exe=ROOT/'xilon_active_balanced/work/copy-grid'
    dst=WORK/f'sum-hybrid-{budget}-{ix:02}.jsonl'
    with subprocess.Popen([str(exe),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,dst.open('w') as f:
        for g,j,m,mode in K:
            n=len(g);G=domain(g,j,mode)
            p.stdin.write(head_line(g,j,n,G).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            R=dict(head=g,first=j,multiplicity=m,status='closed',profile='sum-hybrid',orientation=mode,proof=q['proof'],nodes=q['nodes'])
            f.write(json.dumps(R,separators=(',',':'))+'\n');f.flush()
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=3000);a.add_argument('--workers',type=int,default=4);a.add_argument('--limit',type=int,default=1800);o=a.parse_args()
    I,*_=inputs()
    Q=sorted(((g,j,m,mode) for (g,j),m in I.items() if any(blocks(g,j)) for mode in ('forward','reverse')),
             key=lambda z:(len(z[0])!=8,-z[2],z[1],z[0],z[3]))[:o.limit]
    print(dict(heads=len(Q)),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,Q[i::o.workers],o.nodes) for i in range(o.workers)])
