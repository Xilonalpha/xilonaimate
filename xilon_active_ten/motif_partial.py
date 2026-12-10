"""Certify the equality and impossible arm, without closing the graph."""
import hashlib,json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'xilon_active_complement'))
import round14
from round20 import prepare
from propose import front
from core_wave import models
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from order_guard import guards
from relation_kernel import cases
from motif import anchor,leaf

def run(i):
 h=hashlib.sha256(i.encode()).hexdigest()
 p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];D=models(g,j);n=len(g);hits=0
 A=anchor(g)
 if A is None:return
 u,m,s=A
 for r in z['grafts']:
    for k,L,H in list(front(r)):
        if not L[u+1]==H[u+1]==0:continue
        B=list(guards(g,L))
        if not B:continue
        v,row=B[0]
        if v!=u or row[1]!=0:continue
        R=cases(n,u-1,u,0)
        t=['motif-collision',m,s]
        if not leaf(g,[*D,row,*R[1]],L,H,t,512):continue
        # The strict 'g_(u-1)-g_u<0' child contradicts the derived row.
        T=[[],['rel-open',u-1,u,0,[[[],'diff-cycle'],[[],t],None]]]
        graft(r['proof'],k,[[],['chrono-open',u,0,T]]);hits+=1
 if hits:
    out=Path(__file__).parent/'work'/(h+'.motif')
    out.write_text(json.dumps(z,separators=(',',':'))+'\n')
 print(h,hits,z['pending'],flush=True)

if __name__=='__main__':
 S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
 with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,S))
