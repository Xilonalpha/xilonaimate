"""Preserve verified split frontiers and extend them without root restarts."""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import argparse,hashlib,json,lzma,subprocess
from screen6 import ROOT,WORK,head_line,dmodel,flat_box,phase_wave,check_head
from ratio_replay import activate_ratio
from scope6 import inputs,key
from xilon_checkpoint_core import graft
from motif import geometry
from distinct_motif import leaf as distinct
from coupled_motif import leaf as coupled
from canonical_motif import leaf as canonical

def motif_leaf(g,D,lo,hi,T):
    if geometry(g) is None:return
    for name,f in (('distinct-motif',distinct),('distinct-coupled',coupled),('canonical-motif',canonical)):
        leaf=[name]
        if f(g,D,list(lo),list(hi),T,leaf):return [[],leaf]

def work(job):
    ix,rows,budget,passes,motif=job
    activate_ratio();check_head.HEAD_PREFIX_LIMIT=80
    I,_,_,_=inputs()
    binary=ROOT/'xilon_active_balanced/work/copy-ratio'
    out=WORK/f'frontier-{"motif" if motif else "closed"}-{ix:02}.xz' 
    folder=WORK/'frontiers';folder.mkdir(exist_ok=True)
    with subprocess.Popen([str(binary),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p,lzma.open(out,'wt',preset=3) as f:
        for g,j in rows:
            h=len(g);m=I[g,j];d=dmodel(g,j,'copy-ratio');t=1<<(h-2)
            if dict(d)!=dict(dmodel(g,j,'copy-ratio',True)):raise ValueError('incompatible independent domain')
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
                if key(q)!=(g,j):raise ValueError('wrong stored frontier')
                proof=q['proof']
            else:proof=solve([0]*h,[None]*h)
            for rep in range(passes+1):
                F={};V=phase_wave.check(g,j,h,proof,raw=d,threshold=t,frontier=F)
                if not F or rep==passes:break
                # Preserve all already-proved subtrees. Give the narrowest
                # open cells attention first, without counting partials.
                def merit(item):
                    k,(lo,hi)=item
                    return (sum(10**4 if b is None else b-a for a,b in zip(lo,hi)),k)
                for k,(lo,hi) in sorted(F.items(),key=merit)[:4]:
                    z=motif_leaf(g,d,lo,hi,t) if motif else None
                    graft(proof,k,z or solve(lo,hi))
            q=dict(head=g,first=j,multiplicity=m,profile='copy-ratio',status='partial' if F else 'closed',proof=proof,nodes=sum(V.values()))
            temp.write_bytes(lzma.compress(json.dumps(q,separators=(',',':')).encode(),preset=3));temp.replace(path)
            if not F:f.write(json.dumps(q,separators=(',',':'))+'\n')
            print(ix,m,len(F),q['nodes'],s,flush=True)
        p.stdin.close()
        if p.wait():raise ValueError('producer failed')
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--limit',type=int,default=80);a.add_argument('--budget',type=int,default=300)
    a.add_argument('--passes',type=int,default=2);a.add_argument('--workers',type=int,default=3)
    a.add_argument('--import-frontiers',type=Path);a.add_argument('--motif-only',action='store_true');a.add_argument('--exclude',type=Path,nargs='*',default=[])
    o=a.parse_args();I,_,_,_=inputs();E=set()
    if o.import_frontiers:
        folder=WORK/'frontiers';folder.mkdir(exist_ok=True)
        with lzma.open(o.import_frontiers,'rb') as f:
            for l in f:
                q=json.loads(l);g,j=key(q)
                if (g,j) not in I or I[g,j]!=q['multiplicity'] or q['status']!='partial':raise ValueError('bad imported frontier scope')
                h=hashlib.sha256(json.dumps([g,j],separators=(',',':')).encode()).hexdigest()
                path=folder/(h+'.xz')
                if not path.exists():path.write_bytes(lzma.compress(l,preset=3))
    for path in o.exclude:
        with lzma.open(path,'rt') as f:
            E.update(key(json.loads(l)) for l in f)
    Q=sorted((k for k,m in I.items() if k not in E and (geometry(k[0]) is not None if o.motif_only else m>=4)),key=lambda k:(-I[k],k))[:o.limit]
    with ProcessPoolExecutor(max_workers=o.workers) as p:list(p.map(work,[(i,Q[i::o.workers],o.budget,o.passes,o.motif_only) for i in range(o.workers)]))
