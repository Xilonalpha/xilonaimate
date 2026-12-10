"""Search whole exchange classes, not individual physical configurations."""
import argparse,json,lzma,subprocess
from multiprocessing import Pool
from collections import Counter
from pathlib import Path
from scope15 import ROOT,WORK,inputs,key
from screen15 import blocks,dmodel,head_line,flat_box
from wide_scan import all_paths
from cross_scalar import check_path

def modes(t,j):
    T,P=blocks(t,j)
    if T and P:return 'tri-rising','tri-falling','hybrid-order','reverse-order'
    if T:return 'tri-zero','reverse-order'
    if P:return 'pure-physical','reverse-order'
    return ('copy-grid',)

def plan(I,E):
    open_keys=set(I)-E
    while open_keys:
        g,j=min(open_keys,key=lambda x:(-I[x],x))
        options=[(g,())]+list(all_paths(g,j))
        shapes={t for t,_ in options}
        targets=sorted(x for x in shapes if (x,j) in open_keys)
        open_keys.difference_update((x,j) for x in targets)
        score=sum(I[x,j] for x in targets)
        if len(targets)<2:continue
        targets=[(t,I[t,j]) for t in targets]
        R={}
        for t,_ in options:
            for m in modes(t,j):
                d=dmodel(t,j,m)
                # Compare the principal constraints, discount duplicated/broad bounds.
                tight=sum(1 for a,b in d if b<=0 and any(x==1 for x in a))
                R[t,m]=(-tight,-len(d),t,m)
        yield score,j,targets,[r[-2:] for r in sorted(R.values())]

def worker(job):
    ix,plans,node,tries=job
    bin=ROOT/'xilon_active_balanced/work/copy-grid'
    dst=WORK/f'class-{node}-{ix:02}.jsonl'
    with subprocess.Popen([str(bin),str(node),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,dst.open('w') as f:
        for score,j,targets,options in plans:
            n=len(targets[0][0])
            for t,mode in options[:tries]:
                d=dmodel(t,j,mode)
                p.stdin.write(head_line(t,j,n,d).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
                q=json.loads(p.stdout.readline())
                if q.get('status')!='closed':continue
                for g,m in targets:
                    if t==g:
                        r=dict(head=g,first=j,multiplicity=m,status='closed',profile=mode,proof=q['proof'],nodes=q['nodes'])
                    else:
                        P=dict(all_paths(g,j))
                        if t not in P:continue
                        path=[list(x) for x in P[t]]
                        if check_path(g,j,path)!=t:raise ValueError('bad class witness')
                        r=dict(head=g,first=j,multiplicity=m,status='closed',profile='cross-scalar',exchange=path,source_head=t,source_profile=mode,proof=q['proof'],nodes=q['nodes'])
                    f.write(json.dumps(r,separators=(',',':'))+'\n')
                f.flush()
                print(ix,score,len(targets),mode,flush=True)
                break
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--exclude',type=Path,nargs='*',default=[])
    a.add_argument('--workers',type=int,default=5)
    a.add_argument('--nodes',type=int,default=1600)
    a.add_argument('--tries',type=int,default=3)
    a.add_argument('--limit',type=int,default=400)
    o=a.parse_args();I,*_=inputs();E=set()
    for path in o.exclude:
        with lzma.open(path,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W=sorted(plan(I,E),key=lambda q:-q[0])
    print('classes and cases:',len(W),sum(p[0] for p in W),'selected:',sum(p[0] for p in W[:o.limit]),flush=True)
    W=W[:o.limit]
    with Pool(o.workers) as P:P.map(worker,[(i,W[i::o.workers],o.nodes,o.tries) for i in range(o.workers)])
