"""Search one representative per terminal polynomial family."""
import argparse,json,sys
from itertools import permutations
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_two_rise'))
from produce import certificate,candidates,old
sys.path.insert(0,str(ROOT/'xilon_factor_packets'))
from packets import packets
from factors import components,capped

def signature(p):
    mixed=[i for i,q in enumerate(p) if q<i]
    rules=old.constraints(p)
    lower=old.minima(p)
    choices=[]
    for order in permutations(mixed):
        pos={i:k for k,i in enumerate(order)}
        m=sorted((tuple(sorted(pos[i] for i in a)),f) for f,a in packets(p))
        cols=sorted((lower[i],tuple(i in f for _,f in m),tuple(i in rules[k] for k in order),i)
                    for i,q in enumerate(p) if q==i)
        s=(tuple(k for k,f in m),tuple(c[:-1] for c in cols),tuple(lower[k] for k in order))
        perm=tuple(order)+tuple(c[-1] for c in cols)
        choices.append((s,perm))
    return min(choices)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--count',type=int,default=10)
    a.add_argument('--budget',type=int,default=12000)
    a.add_argument('--offset',type=int,default=0)
    args=a.parse_args()
    families=defaultdict(list)
    for ident,p,j in candidates(args.ledger):
        s,m=signature(p)
        families[s].append((ident,p,m))
    bysize=sorted(families.values(),key=lambda x:-len(x))
    for group in bysize[args.offset:args.offset+args.count]:
        src,p,m=group[0]
        record=certificate(p,0,args.budget,True,True,None,(components,capped))
        transfers=[]
        for ident,q,r in group:
            data=[0]*11
            for i,k in zip(m,r):data[i]=k
            transfers.append(dict(id=ident,mapping=data))
        print(json.dumps({'id':src,'family_size':len(group),'transfers':transfers if record['status']=='closed' else [],**record},separators=(',',':')),flush=True)
