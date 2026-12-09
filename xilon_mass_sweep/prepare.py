"""Generate compact search jobs; no certificate is accepted from this stage."""
import argparse,csv,json,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'xilon_two_rise'))
from produce import candidates, groups, old, rank, packets

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--known',type=Path,action='append',default=[])
    args=a.parse_args()
    proven=set()
    for f in args.known:
        if f.suffix=='.json':
            proven.update(json.loads(f.read_text())['ids'])
        else:
            proven.update(r['id'] for r in map(json.loads,f.read_text().splitlines()) if r['status']=='closed')
    jobs=sorted((r for r in candidates(args.ledger) if r[0] not in proven),key=lambda x:(rank(x[1],x[2]),x[0]))
    for ident,p,j in jobs:
        s=old.poly(p);lo=old.minima(p)
        d={k:v for k,v in old.constraints(p).items() if v}
        order=groups(p,s,lo,d,j)
        packet_masks=[sum(1<<i for i in f) for f,_ in packets(p)]
        row=[ident,j,*p,*lo,len(order)]
        for g in order:row += [len(g),*g]
        row += [len(packet_masks),*packet_masks]
        print(*row)
