"""Generate one-node purely geometric witnesses for inconsistent gap rules."""
import argparse,json
from pathlib import Path
from produce import cases,geom,positive_cycle

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    args=a.parse_args()
    for ident,f,p,j in cases(args.ledger,args.prior):
        n=len(p);r,lo,rs,d=geom(f,p,j)
        groups=[[i] for i in range(n)]
        cycle=positive_cycle(n,lo,rs,r,d,groups)
        if cycle:
            print(json.dumps(dict(id=ident,status='closed',groups=groups,
                 components=[list(range(n))],proof=[[],['cycle',cycle]],nodes=1,types={'cycle':1}),separators=(',',':')))
