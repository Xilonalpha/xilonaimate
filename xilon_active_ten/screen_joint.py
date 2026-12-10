"""Produce exact sparse-prefix leaves on current inherited frontiers."""
import hashlib,json,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'xilon_active_complement'))
import round14
from round20 import prepare
from propose import front
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from joint_guard import propose

def scan(i):
    s=hashlib.sha256(i.encode()).hexdigest();p=P/'xilon_active_phase'/'work'/(s+'.parent')
    q=prepare(p);g,j=model_register()[i]
    hits=0
    for r in q['grafts']:
        for k,L,H in list(front(r)):
            z=propose(g,j,L,H)
            if z:graft(r['proof'],k,[[],z]);hits+=1
    q['pending']-=hits
    if hits:p.with_suffix('.jointcorners').write_text(json.dumps(q,separators=(',',':'))+'\n')
    print(s,hits,q['pending'],flush=True)
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=4) as e:
        list(e.map(scan,json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']))
