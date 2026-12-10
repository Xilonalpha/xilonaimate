"""Screen the remaining cells for the uniform dyadic-gap certificate."""
import argparse,json
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from pathlib import Path
from round20 import scope,prepare
from propose import front
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from barrier_kernel import explain

def run(f):
    from fractions import Fraction
    p=prepare(f);G,j=model_register()[p['id']]
    targets=[(t,r) for t,u in enumerate((j,len(G))) for r in range(u)
             if all(G[k]==(k,k) for k in range(r,u))]
    found=0
    for g in p['grafts']:
        for k,lo,hi in list(front(g)):
            for t,r in targets:
                if explain(G,j,lo,t,r):
                    graft(g['proof'],k,[[],['dyadic-barrier',t,r]])
                    found+=1;break
    p['pending']-=found
    if found:
        d=f.with_suffix('.barrier');tmp=f.with_suffix('.barrier.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(d)
    return found,p['pending'],f.stem

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);z=a.parse_args()
    R=scope();model_register()
    files=[f for f in sorted(z.work.glob('*.parent')) if json.loads(f.read_bytes())['id'] in R]
    with ProcessPoolExecutor(5) as ex:
        for x in ex.map(run,files):print(*x,flush=True)
