"""Generate mantissa-coupled quotient certificates for currently open heads."""
import argparse
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_exhaustivity_live'))
from ledger_wave import recover
from mantissa_quotient import cap,checked_cap

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('--old',type=Path,nargs='+',required=True)
    p.set_defaults(foundation=None)
    a=p.parse_args()
    M,_,known,_,_=recover(a)
    for (g,j),m in sorted(M.items()):
        if (g,j) in known:continue
        w=cap(g,j)
        if w<=1<<(len(g)-2):
            c=checked_cap(g,j)
            if c!=w:raise ValueError(f'checker and generator disagree: {(g,j,w,c)}')
            print(json.dumps(dict(status='mantissa_quotient',head=g,first=j,multiplicity=m,cap=c),
                             separators=(',',':')))
