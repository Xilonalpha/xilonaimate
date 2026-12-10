"""Generate exact candidates for the single missing cover branch."""
import argparse,json,subprocess
from multiprocessing import Pool
from pathlib import Path
from scope17 import ROOT,WORK
from screen15 import head_line,flat_box,dmodel,blocks
from lightweight import checked

def worker(job):
    ix,plans,node,engine=job
    b=ROOT/'xilon_active_balanced'/'work'/engine
    with subprocess.Popen([str(b),str(node),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,(WORK/f'aux17-{node}-{ix:02}.jsonl').open('w') as f:
        for (g,j),m in plans:
            n=len(g);T,P=blocks(g,j)
            mode='hybrid-order' if T and P else 'tri-zero' if T else 'pure-physical' if P else 'copy-grid'
            d=dmodel(g,j,mode)
            p.stdin.write(head_line(g,j,n,d).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            q=json.loads(p.stdout.readline())
            if q['status']!='closed':continue
            R=dict(head=g,first=j,status='closed',profile=mode,proof=q['proof'],nodes=q['nodes'])
            f.write(json.dumps(R,separators=(',',':'))+'\n');f.flush()
            print(dict(worker=ix,reach=m,size=n,nodes=q['nodes']),flush=True)
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('plan',type=Path);a.add_argument('--nodes',type=int,default=1500);a.add_argument('--limit',type=int,default=480);a.add_argument('--workers',type=int,default=3);a.add_argument('--engine',default='copy-grid');o=a.parse_args()
    S=[]
    for (g,j),m in json.loads(o.plan.read_bytes()):
        h=tuple(map(tuple,g))
        if not checked(h,j):S.append(((h,j),m))
    S=sorted(S,key=lambda c:(-c[1],len(c[0][0]),c[0]))[:o.limit]
    print(dict(auxiliary=len(S),top_plan=o.plan.name),flush=True)
    with Pool(o.workers) as P:P.map(worker,[(i,S[i::o.workers],o.nodes,o.engine) for i in range(o.workers)])
