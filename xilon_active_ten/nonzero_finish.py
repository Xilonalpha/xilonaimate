"""Refine the finite equal-pure-gap slices that survived the first pass."""
import argparse,hashlib,json,sys,subprocess
from contextlib import ExitStack
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from solve_motif import front,graft,anchor,guards,prepare,model_register,models,P
from nonzero_motif import reduce
from core_wave import head_line,flat_box

def run(job):
 i,budget=job
 h=hashlib.sha256(i.encode()).hexdigest();p=P/'xilon_active_phase'/'work'/(h+'.parent')
 O=Path(__file__).parent/'work'
 f=next((x for x in (O/(h+s) for s in ('.unified','.dist')) if x.is_file()),None)
 z=json.loads(f.read_text()) if f is not None else prepare(p)
 g,j=model_register()[i];D=models(g,j);n=len(g)
 u,*_=anchor(g);hits=0
 with ExitStack() as stack:
    engines=(P/'xilon_active_balanced'/'work'/'pair',P/'xilon_active_balanced'/'work'/'geom',P/'xilon_active_relational'/'work'/'axis')
    e=[stack.enter_context(subprocess.Popen([str(e),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)) for e in engines]
    def finish(DD,L,H,lim=3):
        q=head_line(g,j,n,DD).rstrip()
        for p in e[:lim]:
            p.stdin.write(q+' '+flat_box(L,H)+'\n');p.stdin.flush()
            Q=json.loads(p.stdout.readline())
            if Q['status']=='closed':return Q['proof']
        return None
    def by_gap(DD,L,H,k,d):
        if H[k]==L[k]:return finish(DD,L,H)
        t=min(H[k],L[k]+d) if H[k] is not None else L[k]+d
        if H[k]==t:return finish(DD,L,H)
        l=list(L);r=list(H);r[k]=t;l[k]=t+1
        a=finish(DD,L,r)
        if a is None:return
        b=finish(DD,l,H)
        if b is not None:return [[],['split',k,t,a,b]]
    def bands(DD,L,H,k,d):
        a=L[k];b=H[k]
        if b is None or b-a>400:return None
        def go(L,H):
            l,u=L[k],H[k]
            if u-l<=d:return finish(DD,L,H)
            t=l+d;hi=list(H);lo=list(L);hi[k]=t;lo[k]=t+1
            X=finish(DD,L,hi)
            if X is None:return None
            Y=go(lo,H)
            if Y is not None:return [[],['split',k,t,X,Y]]
        return go(L,H)
    for r in z['grafts']:
        for k,L,H in list(front(r)):
            if L[u]<1 or L[u+1]<1:continue
            B=list(guards(g,L))
            if not B:continue
            v,row=B[0]
            if v!=u or row[1]>1:continue
            DD=[*D,row];Q=[]
            ok=reduce(g,DD,L,H,512,lambda lo,hi,rel: (Q.append((lo,hi,rel)) or True))
            if not ok:continue
            children=[];missing=0
            for ix,(lo,hi,rel) in enumerate(Q):
                A=finish([*DD,*rel],lo,hi)
                if A is None:
                    print(h,'difficult slice',ix,len(Q),lo,hi,flush=True)
                    for k2 in (u+1,u,u-1,n-1):
                        A=by_gap([*DD,*rel],lo,hi,k2,1)
                        if A is not None:break
                if A is None:A=bands([*DD,*rel],lo,hi,n-1,4)
                if A is None:missing+=1
                children.append(A)
            print(h,'all slices',len(Q),missing,flush=True)
            if missing:continue
            T=[[],['nonzero-cover',children]]
            graft(r['proof'],k,[[],['chrono-order',u,row[1],T]]);hits+=1;z['pending']-=1
            q=O/(h+'.unified');q.with_suffix('.nz-tmp').write_text(json.dumps(z,separators=(',',':'))+'\n');q.with_suffix('.nz-tmp').replace(q)
    for p in e:
        p.stdin.close()
        if p.wait():raise ValueError('bad producer exit')
 print('done',h,hits,z['pending'],flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=30000)
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,[(i,o.nodes) for i in S]))
