"""Both zero arms and all positive-gap cases, with independent coverage."""
import argparse,hashlib,json,sys,subprocess
from contextlib import ExitStack
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from solve_motif import front,graft,anchor,guards,prepare,model_register,models,P
from canonical_motif import reduce as zero
from nonzero_motif import reduce as nonzero
from core_wave import head_line,flat_box
from equal_joins import leaf as equal

def run(job):
 i,budget=job
 h=hashlib.sha256(i.encode()).hexdigest();p=P/'xilon_active_phase'/'work'/(h+'.parent')
 O=Path(__file__).parent/'work'
 known=[O/(h+s) for s in ('.unified','.dist','.nonzero')]
 f=next((x for x in known if x.is_file()),None)
 z=json.loads(f.read_text()) if f is not None else prepare(p)
 g,j=model_register()[i];D=models(g,j);n=len(g)
 A=anchor(g)
 if A is None:return
 u,m,s=A;hits=0;tries=0
 with ExitStack() as stack:
    procs=[stack.enter_context(subprocess.Popen([str(e),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True))
               for e in (P/'xilon_active_balanced'/'work'/'pair',P/'xilon_active_balanced'/'work'/'geom',P/'xilon_active_relational'/'work'/'axis')]
    def basic(DD,L,H,attempt=1):
        for proc in procs[:attempt]:
            q=head_line(g,j,n,DD).rstrip()
            proc.stdin.write(q+' '+flat_box(L,H)+'\n');proc.stdin.flush()
            Q=json.loads(proc.stdout.readline())
            if Q['status']=='closed':return Q['proof']
        return None
    def go(DD,L,H,depth=0):
        for k in (u+1,u):
            if L[k]==0 and H[k]!=0 and L[u+(int(k==u))]!=0:
                ll=list(L);hh=list(H);ll[k]=1;hh[k]=0
                A=go(DD,L,hh,depth+1)
                if A is None:return None
                B=go(DD,ll,H,depth+1)
                if B is not None:return [[],['split',k,0,A,B]]
                return None
        if equal(g,DD,L,H,512,['equal-join']):return [[],['equal-join']]
        if L[u]==H[u]==0 or L[u+1]==H[u+1]==0:
            Q=[]
            ok=zero(g,DD,L,H,512,lambda lo,hi: (Q.append((lo,hi)) or len(Q)<4000))
            if ok:
                children=[]
                for lo,hi in Q:
                    T=basic(DD,lo,hi,2)
                    if T is None:break
                    children.append(T)
                if len(children)==len(Q):return [[],['canonical-cover',children]]
        elif L[u]>=1 and L[u+1]>=1:
            Q=[]
            ok=nonzero(g,DD,L,H,512,lambda lo,hi,rel: (Q.append((lo,hi,rel)) or True))
            if ok:
                children=[]
                for lo,hi,rel in Q:
                    T=basic([*DD,*rel],lo,hi,2)
                    if T is None:break
                    children.append(T)
                if len(children)==len(Q):return [[],['nonzero-cover',children]]
        # If both variables straddle zero, partition one explicitly and retry.
        if depth<2 and all(L[k]==0 and H[k]!=0 for k in (u,u+1)):
            k=u+1;ll=list(L);hh=list(H);ll[k]=1;hh[k]=0
            A=go(DD,L,hh,depth+1);B=None if A is None else go(DD,ll,H,depth+1)
            if B is not None:return [[],['split',k,0,A,B]]
        return basic(DD,L,H,2)
    for r in z['grafts']:
        for k,L,H in list(front(r)):
            G=list(guards(g,L))
            if not G:continue
            u2,row=G[0]
            if u2!=u:continue
            tries+=1
            X=go([*D,row],L,H)
            if X is None:continue
            graft(r['proof'],k,[[],['chrono-order',u,row[1],X]]);hits+=1;z['pending']-=1
            dst=O/(h+'.unified');tmp=dst.with_suffix('.tmp')
            tmp.write_text(json.dumps(z,separators=(',',':'))+'\n');tmp.replace(dst)
            print(h,'closure',hits,z['pending'],flush=True)
    for p in procs:
        p.stdin.close()
        if p.wait():raise ValueError('bad producer exit')
 print('done',h,tries,hits,z['pending'],flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=8000)
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,[(i,o.nodes) for i in S]))
