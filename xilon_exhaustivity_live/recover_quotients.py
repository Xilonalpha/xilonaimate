"""Generate candidate certificates from sound pure factor runs."""
import argparse
from pathlib import Path
import json
from ledger_wave import recover
from binomial_quotient import fast_cap


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('--old',type=Path,nargs='+',required=True)
    p.set_defaults(foundation=None)
    a=p.parse_args()
    M,_,known,_,_=recover(a)
    for (g,j),m in sorted(M.items()):
        if (g,j) in known:continue
        w=fast_cap(g,j)
        if w<=1<<(len(g)-2):
            print(json.dumps(dict(status='binomial',head=g,first=j,multiplicity=m,cap=w),
                             separators=(',',':')))
