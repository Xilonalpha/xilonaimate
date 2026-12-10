"""Producer for the finite collection of pure equality slices."""
import argparse,hashlib,json,sys,subprocess
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from solve_motif import front,graft,anchor,guards,prepare,model_register,models,P
from nonzero_motif import reduce
from core_wave import head_line,flat_box

def run(job):
 i,budget=job
 h=hashlib.sha256(i.encode()).hexdigest();p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];D=models(g,j);n=len(g)
 A=anchor(g)
 if A is None:return
 u,m,s=A;hits=0;tries=0;O=Path(__file__).parent/'work'
 with subprocess.Popen([str(P/'xilon_active_balanced'/'work'/'pair'),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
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
            tries+=1;children=[];missing=0
            for lo,hi,rel in Q:
                q=head_line(g,j,n,[*DD,*rel]).rstrip()
                proc.stdin.write(q+' '+flat_box(lo,hi)+'\n');proc.stdin.flush()
                sub=json.loads(proc.stdout.readline())
                if sub['status']!='closed':missing+=1;break
                children.append(sub['proof'])
            if missing:continue
            T=[[],['nonzero-cover',children]]
            graft(r['proof'],k,[[],['chrono-order',u,row[1],T]]);hits+=1;z['pending']-=1
            (O/(h+'.nonzero')).write_text(json.dumps(z,separators=(',',':'))+'\n')
    proc.stdin.close()
    if proc.wait():raise ValueError('bad producer exit')
 print('done',h,tries,hits,z['pending'],flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=8000)
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,[(i,o.nodes) for i in S]))
