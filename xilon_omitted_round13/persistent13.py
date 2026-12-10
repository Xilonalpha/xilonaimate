"""Continue high-multiplicity proof frontiers without re-solving closed leaves."""
import argparse,hashlib,json,lzma,subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from screen13 import ROOT,WORK,head_line,dmodel,flat_box,phase_wave,check_head,activate_grid,blocks,tri_edges,physical_edges
from scope13 import inputs,key
from xilon_checkpoint_core import graft

def label(g,j):
    if all(blocks(g,j)):return 'hybrid-order'
    if tri_edges(g,j):return 'tri-zero'
    if physical_edges(g,j):return 'pure-physical'
    return 'copy-grid'

def run(job):
    ix,rows,budget,steps,fan=job
    activate_grid();check_head.HEAD_PREFIX_LIMIT=80
    I,_,_,_=inputs()
    binary=ROOT/'xilon_active_balanced/work/copy-grid'
    out=WORK/f'priority-{budget}-{ix:02}.jsonl'
    folder=WORK/'priority-frontiers';folder.mkdir(exist_ok=True)
    with subprocess.Popen([str(binary),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,out.open('w') as f:
        for g,j in rows:
            h=len(g);m=I[g,j];mode=label(g,j);d=dmodel(g,j,mode);t=1<<(h-2)
            if dict(d)!=dict(dmodel(g,j,mode,True)):raise ValueError('incompatible independent domain')
            head=head_line(g,j,h,d).rstrip()
            def solve(lo,hi):
                p.stdin.write(head+' '+flat_box(lo,hi)+'\n');p.stdin.flush()
                q=json.loads(p.stdout.readline())
                if q['status'] not in ('partial','closed'):raise ValueError('bad branch reply')
                return q['proof']
            s=hashlib.sha256(json.dumps([g,j],separators=(',',':')).encode()).hexdigest()
            path=folder/(s+'.xz');temp=folder/(s+'.tmp')
            if path.exists():
                q=json.loads(lzma.decompress(path.read_bytes()))
                if key(q)!=(g,j) or q['profile']!=mode:raise ValueError('wrong stored frontier')
                proof=q['proof']
            else:proof=solve([0]*h,[None]*h)
            for rep in range(steps+1):
                F={};V=phase_wave.check(g,j,h,proof,raw=d,threshold=t,frontier=F)
                if not F or rep==steps:break
                # Prioritize the shallowest open branches first so neither
                # side of a wide split is starved by tiny deep descendants.
                def merit(item):
                    k,(lo,hi)=item
                    return (len(k),sum(200 if b is None else b-a for a,b in zip(lo,hi)),k)
                for k,(lo,hi) in sorted(F.items(),key=merit)[:fan]:graft(proof,k,solve(lo,hi))
            q=dict(head=g,first=j,multiplicity=m,profile=mode,status='partial' if F else 'closed',proof=proof,nodes=sum(V.values()),pending=len(F))
            line=json.dumps(q,separators=(',',':'))+'\n'
            temp.write_bytes(lzma.compress(line.encode(),preset=2));temp.replace(path)
            if not F:f.write(line);f.flush()
            print(ix,m,len(F),q['nodes'],s,flush=True)
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--limit',type=int,default=80);a.add_argument('--budget',type=int,default=1400)
    a.add_argument('--steps',type=int,default=2);a.add_argument('--workers',type=int,default=3);a.add_argument('--fan',type=int,default=4)
    a.add_argument('--resume-best',action='store_true');a.add_argument('--offset',type=int,default=0);a.add_argument('--minimum',type=int,default=4)
    a.add_argument('--exclude',type=Path,nargs='*',default=[])
    o=a.parse_args();I,_,_,_=inputs();E=set()
    for path in o.exclude:
        with lzma.open(path,'rt') as f:E.update(key(json.loads(l)) for l in f)
    if o.resume_best:
        from fractions import Fraction
        def unresolved(p):
            x=p[1]
            return 1 if x=='pending' else unresolved(x[3])+unresolved(x[4]) if isinstance(x,list) and x[0]=='split' else 0
        W=[]
        for path in (WORK/'priority-frontiers').glob('*.xz'):
            q=json.loads(lzma.decompress(path.read_bytes()));k=key(q)
            if k not in I or k in E or q['status']!='partial' or I[k]<o.minimum:continue
            n=q.get('pending')
            if n is None:n=unresolved(q['proof'])
            if n>0:W.append((Fraction(n,I[k]),q['nodes'],-I[k],k))
        Q=[r[-1] for r in sorted(W)][o.offset:o.offset+o.limit]
    else:
        Q=sorted((k for k,m in I.items() if m>=o.minimum and k not in E),key=lambda k:(-I[k],k))[o.offset:o.offset+o.limit]
    with ProcessPoolExecutor(max_workers=o.workers) as p:
        list(p.map(run,[(i,Q[i::o.workers],o.budget,o.steps,o.fan) for i in range(o.workers)]))
