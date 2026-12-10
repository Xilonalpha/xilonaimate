"""Generate children for exact canonical power-head exhaustion."""
import argparse,hashlib,json,sys,subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from solve_motif import engine,front,graft,anchor,guards,cases,prepare,model_register,models,P
from canonical_motif import reduce
from core_wave import head_line,flat_box

def run(job):
 i,budget=job
 h=hashlib.sha256(i.encode()).hexdigest();p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];D=models(g,j);n=len(g)
 A=anchor(g)
 if A is None:return
 u,m,s=A;hits=0;O=Path(__file__).parent/'work'
 with subprocess.Popen([str(P/'xilon_active_balanced'/'work'/'pair'),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
    for r in z['grafts']:
        for k,L,H in list(front(r)):
            if not L[u+1]==H[u+1]==0:continue
            B=list(guards(g,L))
            if not B:continue
            v,row=B[0]
            if v!=u or row[1]!=0:continue
            N=cases(n,u-1,u,0)
            DD=[*D,row,*N[2]]
            Q=[]
            reduce(g,DD,L,H,512,lambda lo,hi: (Q.append((lo,hi)) or len(Q)<4000))
            print(h,r['path'],k,'cells',len(Q),flush=True)
            if len(Q)>=4000:continue
            q=head_line(g,j,n,DD).rstrip();A=[];open_=0
            saved=O/(h+'.canonical-pending')
            for ix,(lo,hi) in enumerate(Q):
                proc.stdin.write(q+' '+flat_box(lo,hi)+'\n');proc.stdin.flush()
                sub=json.loads(proc.stdout.readline())
                if sub['status']!='closed':
                    A.append(None);open_+=1
                else:A.append(sub['proof'])
                if (ix+1)%40==0:print(h,'cells done',ix+1,'unclosed',open_,flush=True)
            print(h,'finished',len(Q),open_,flush=True)
            if open_:
                saved.write_text(json.dumps(dict(id=i,path=r['path'],key=k,lo=L,hi=H,boxes=Q,proofs=A),separators=(',',':'))+'\n')
                continue
            t=['motif-collision',m,s]
            Rt=[[],['canonical-cover',A]]
            T=[[],['rel-cover',u-1,u,0,[[[],'diff-cycle'],[[],t],Rt]]]
            graft(r['proof'],k,[[],['chrono-order',u,0,T]]);hits+=1;z['pending']-=1
            (O/(h+'.dist')).write_text(json.dumps(z,separators=(',',':'))+'\n')
    proc.stdin.close()
    if proc.wait():raise ValueError('bad producer exit')
 print('done',h,hits,z['pending'],flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=8000)
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,[(i,o.nodes) for i in S]))
