"""Resume a proof exactly at open cells, preserving closed siblings."""
import argparse,hashlib,json,sys,subprocess
from contextlib import ExitStack
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'xilon_active_complement'))
import round14
from round20 import prepare
from propose import front
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from order_guard import guards
from corners import propose as corners
from sparse_prefix import propose as sparse

def run(job):
 i,budget,waves,mode=job
 h=hashlib.sha256(i.encode()).hexdigest()
 p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];D=models(g,j);n=len(g)
 stable=P/'xilon_active_balanced'/'work'
 engines=(stable/'pair',stable/'geom',P/'xilon_active_relational'/'work'/'axis',stable/'barrier')
 def size(T):return round14.mosaic.tree_counts(T)
 with ExitStack() as stack:
    E=[stack.enter_context(subprocess.Popen([str(e),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)) for e in engines]
    def make(q,L,H,proc,extra=()):
        line=head_line(g,j,n,[*D,*extra]).rstrip()
        proc.stdin.write(line+' '+flat_box(L,H)+'\n');proc.stdin.flush()
        return json.loads(proc.stdout.readline())['proof']
    for r in z['grafts']:
        for k,L,H in list(front(r)):
            G=list(guards(g,L));u=row=None
            if G:u,row=G[0]
            Q=(row,) if row is not None else ()
            pp=dict(box=(L,H),proof=[[],'pending'])
            for w in range(waves):
                open_=list(front(pp))
                if not open_:break
                print('wave',h,mode,w,len(open_),flush=True)
                if len(open_)>120:break
                for ii,(k2,lo,hi) in enumerate(open_):
                    t=corners(g,j,lo,hi) or sparse(g,j,lo,hi)
                    if t:T=[[],t]
                    else:
                        proc=E[(ii+w+mode)%len(E)]
                        if not w and mode in (1,2) and row is not None:
                            from relation_kernel import cases
                            a,b=u-1,u
                            d=0
                            Z=[make(i,lo,hi,proc,(*Q,*branch)) for branch in cases(n,a,b,d)]
                            if not any(size(x)[0] for x in Z):T=[[],['rel-cover',a,b,d,Z]]
                            else:T=make(i,lo,hi,proc,Q)
                        else:T=make(i,lo,hi,proc,Q)
                    if k2:graft(pp['proof'],k2,T)
                    else:pp['proof']=T
            if not list(front(pp)):
                z['pending']-=1
                T=pp['proof'] if not Q else [[],['chrono-order',u,row[1],pp['proof']]]
                graft(r['proof'],k,T)
 q=Path(__file__).parent/'work'/(h+'-'+str(mode)+'.forest')
 q.write_text(json.dumps(z,separators=(',',':'))+'\n')
 print('done',h,mode,z['pending'],flush=True)
if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=30000);a.add_argument('--waves',type=int,default=4);a.add_argument('--modes',type=int,default=2)
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:
    list(e.map(run,[(i,o.nodes,o.waves,m) for i in S for m in range(o.modes)]))
