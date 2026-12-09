"""Induct along sorted pure tails, using no phase hypothesis at the source."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_two_rise'))
from produce import certificate
from factors import components,capped

def cases():
    yield tuple([0,0,1,3,3]+list(range(5,11)))
    yield tuple([0,0,0,3,4,4]+list(range(6,11)))
    yield tuple([0,0,1,3,3,5,5]+list(range(7,11)))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--family',type=int,default=0)
    a.add_argument('--budget',type=int,default=35000)
    a.add_argument('--from-n',type=int,default=0)
    args=a.parse_args()
    representative=list(cases())[args.family]
    root=max(i+1 for i,q in enumerate(representative) if i!=q)
    for n in range(max(root,args.from_n),12):
        p=representative[:n]
        r=certificate(p,0,args.budget,True,True,None,(components,capped),n>root)
        print(json.dumps(r,separators=(',',':')),flush=True)
        if r['status']!='closed':break
