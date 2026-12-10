"""Try exact binary interval weights on the remaining boxes."""
import argparse,json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from round17 import scope
from round20 import prepare
from propose import front
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from band import caps

def run(f):
    p=prepare(f);G,j=model_register()[p['id']]
    found=0
    for g in p['grafts']:
        for k,lo,hi in list(front(g)):
            W=caps(G,j,lo,hi)
            if min(W)<=0 or W[-1]<=512:
                graft(g['proof'],k,[[],'pop-band'])
                found+=1
    p['pending']-=found
    if found:
        d=f.with_suffix('.band');tmp=f.with_suffix('.band.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(d)
    return found,p['pending'],f.stem

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);z=a.parse_args()
    R=scope();model_register()
    files=[f for f in sorted(z.work.glob('*.parent')) if json.loads(f.read_bytes())['id'] in R]
    with ProcessPoolExecutor(5) as ex:
        for x in ex.map(run,files):print(*x,flush=True)
