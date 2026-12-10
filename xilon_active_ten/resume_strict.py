"""Refine only the unproved strict children of existing exact splits."""
import argparse,hashlib,json,sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.setrecursionlimit(10000)
from solve_motif import engine,front,graft,anchor,guards,cases,prepare,model_register,models,P

def run(job):
 i,budget,waves,policy=job
 h=hashlib.sha256(i.encode()).hexdigest()
 p=P/'xilon_active_phase'/'work'/(h+'.parent')
 O=Path(__file__).parent/'work'
 v=O/(h+'.strict');d=json.loads(v.read_text())
 q=prepare(p);g,j=model_register()[i]
 D=models(g,j);n=len(g);u,m,s=anchor(g);L,H=d['lo'],d['hi']
 v,row=list(guards(g,L))[0]
 assert u==v and row[1]==0
 N=cases(n,u-1,u,0);base=(*D,row,*N[2]);steps=0
 r=dict(box=(L,H),proof=d['root'])
 for w in range(waves):
    C=list(front(r));print(h,'wave',w,len(C),flush=True)
    if not C or len(C)>150:break
    for key,lo,hi in C:
        Q,A,B,E=engine(g,j,base,budget,lo,hi,policy)
        if key:graft(r['proof'],key,Q)
        else:r['proof']=Q
        steps+=A
    new=len(list(front(r)))
    d['root']=r['proof'];d['open']=new
    dst=O/(h+'.strict-next')
    dst.write_text(json.dumps(d,separators=(',',':'))+'\n')
 if not d['open']:
    t=[[],['motif-collision',m,s]]
    X=[[],['rel-cover',u-1,u,0,[[[],'diff-cycle'],t,r['proof']]]]
    a=next(x for x in q['grafts'] if x['path']==d['path'])
    graft(a['proof'],d['key'],[[],['chrono-order',u,0,X]])
    q['pending']-=1
    (O/(h+'.dist')).write_text(json.dumps(q,separators=(',',':'))+'\n')
 print('done',h,d['open'],steps,flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--nodes',type=int,default=20000);a.add_argument('--waves',type=int,default=6)
 a.add_argument('--policy',type=int,default=1);o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if (Path(__file__).parent/'work'/(hashlib.sha256(i.encode()).hexdigest()+'.strict')).is_file()]
 with ProcessPoolExecutor(max_workers=2) as e:list(e.map(run,[(i,o.nodes,o.waves,o.policy) for i in S]))
