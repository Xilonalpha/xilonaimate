"""Run exact subtree searches subject to verified chronology inequalities."""
import argparse,hashlib,json,sys,subprocess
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

def run(job):
 i,budget,engine=job
 h=hashlib.sha256(i.encode()).hexdigest()
 p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];D=models(g,j);n=len(g);hits=0
 e=P/'xilon_active_balanced'/'work'/engine
 with subprocess.Popen([str(e),str(budget),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
    for r in z['grafts']:
        for k,L,H in list(front(r)):
            G=list(guards(g,L))
            if not G:continue
            u,row=G[0]
            line=head_line(g,j,n,[*D,row]).rstrip()
            proc.stdin.write(line+' '+flat_box(L,H)+'\n');proc.stdin.flush()
            q=json.loads(proc.stdout.readline())
            if q['status']=='closed':
                graft(r['proof'],k,[[],['chrono-order',u,row[1],q['proof']]])
                hits+=1
    proc.stdin.close()
    if proc.wait():raise ValueError('bad engine exit')
 z['pending']-=hits
 if hits:
    out=Path(__file__).parent/'work'/(h+'.'+engine+'.chron')
    out.write_text(json.dumps(z,separators=(',',':'))+'\n')
 print(h,engine,hits,z['pending'],flush=True)

if __name__=='__main__':
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--prefix',action='append',default=[])
 a.add_argument('--nodes',type=int,default=20000);a.add_argument('--engines',default='pair,geom')
 o=a.parse_args()
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 S=[i for i in S if not o.prefix or any(hashlib.sha256(i.encode()).hexdigest().startswith(x) for x in o.prefix)]
 with ProcessPoolExecutor(max_workers=4) as e:
    list(e.map(run,[(i,o.nodes,k) for i in S for k in o.engines.split(',')]))
