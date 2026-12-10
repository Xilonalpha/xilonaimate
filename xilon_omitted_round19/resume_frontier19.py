"""Replay inherited exact split trees and attack only their unfinished leaves."""
import argparse,hashlib,json,lzma,subprocess
from fractions import Fraction
from multiprocessing import Pool
from pathlib import Path
from scope19 import ROOT,WORK,inputs,key
from screen15 import head_line,flat_box,dmodel,phase_wave,check_head,activate_grid
from xilon_checkpoint_core import graft

def unresolved(p):
    x=p[1]
    if x=='pending':return 1
    if isinstance(x,list) and x[0]=='split':return unresolved(x[3])+unresolved(x[4])
    return 0

def run(job):
    ix,K,budget,rounds,out_folder=job
    exe=ROOT/'xilon_active_balanced/work/copy-grid'
    D0=WORK/out_folder;D0.mkdir(exist_ok=True)
    activate_grid();check_head.HEAD_PREFIX_LIMIT=80
    with subprocess.Popen([str(exe),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,(WORK/f'resumed-{budget}-{ix:02}.jsonl').open('w') as f:
        for path,m in K:
            a=json.loads(lzma.decompress(path.read_bytes()));g,j=key(a);n=len(g);mode=a['profile']
            d=dmodel(g,j,mode)
            if dict(d)!=dict(dmodel(g,j,mode,True)):raise ValueError('bad inherited constraints')
            T=a['proof'];header=head_line(g,j,n,d).rstrip()
            U={};V=phase_wave.check(g,j,n,T,raw=d,threshold=1<<(n-2),frontier=U)
            if len(U)!=unresolved(T):raise ValueError('incorrect inherited frontier')
            for _ in range(rounds):
                if not U:break
                for k,(lo,hi) in sorted(U.items(),key=lambda z:(len(z[0]),sum(z[1][0]),z[0])):
                    p.stdin.write(header+' '+flat_box(lo,hi)+'\n');p.stdin.flush()
                    q=json.loads(p.stdout.readline())
                    if q.get('status') not in ('partial','closed'):raise ValueError('bad subproof')
                    graft(T,k,q['proof'])
                U={};V=phase_wave.check(g,j,n,T,raw=d,threshold=1<<(n-2),frontier=U)
            r=dict(head=g,first=j,multiplicity=m,status='partial' if U else 'closed',profile=mode,
                   proof=T,nodes=sum(V.values()),pending=len(U))
            line=json.dumps(r,separators=(',',':'))+'\n'
            tmp=D0/(path.stem+'.tmp');tmp.write_bytes(lzma.compress(line.encode(),preset=2));tmp.replace(D0/path.name)
            if not U:f.write(line);f.flush()
            print(dict(worker=ix,multiplicity=m,pending=len(U),nodes=r['nodes'],id=path.stem),flush=True)
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='+',required=True)
    a.add_argument('--source',type=Path,default=ROOT/'xilon_omitted_round13/work/priority-frontiers');a.add_argument('--out-folder',default='resumed-frontiers');a.add_argument('--offset',type=int,default=0);a.add_argument('--skip-checkpoints',type=Path,nargs='*',default=[]);a.add_argument('--limit',type=int,default=30);a.add_argument('--workers',type=int,default=4);a.add_argument('--rounds',type=int,default=1);a.add_argument('--nodes',type=int,default=4800);o=a.parse_args()
    I,*_=inputs();E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    O={p.name for d in o.skip_checkpoints for p in d.glob('*.xz')}
    W=[]
    for p in o.source.glob('*.xz'):
        if p.name in O:continue
        q=json.loads(lzma.decompress(p.read_bytes()));k=key(q)
        if k not in I or k in E or q.get('status')=='closed':continue
        n=q.get('pending')
        if n is None:n=unresolved(q['proof'])
        W.append((Fraction(n,I[k]),n,-I[k],q['nodes'],p))
    K=[(p,-m) for _,_,m,_,p in sorted(W)[o.offset:o.offset+o.limit]]
    print(dict(heads=len(K),physical=sum(x[1] for x in K)),flush=True)
    with Pool(o.workers) as P:P.map(run,[(i,K[i::o.workers],o.nodes,o.rounds,o.out_folder) for i in range(o.workers)])
