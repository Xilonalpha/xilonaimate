"""Select representatives with the longest pure suffix and prove by induction."""
import argparse,json,sys
from collections import defaultdict
from pathlib import Path
from run import candidates,signature,certificate
from factors import components,capped

def pure_tail_start(p):
    return max((i+1 for i,q in enumerate(p) if i!=q),default=2)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--rank',type=int,nargs='+',required=True)
    a.add_argument('--budget',type=int,default=80000)
    a.add_argument('--from-n',type=int,default=0)
    args=a.parse_args()
    doc=json.loads(args.prior.read_text())
    prior=set(doc['ids'])|set(doc.get('previous_ids',[]))
    clusters=defaultdict(list)
    for ident,p,j in candidates(args.ledger):
        if ident not in prior:
            clusters[signature(p)[0]].append(p)
    bysize=sorted(clusters.values(),key=len,reverse=True)
    for rank in args.rank:
        group=bysize[rank]
        p=min(group,key=lambda p:(pure_tail_start(p),p))
        start=pure_tail_start(p)
        for n in range(max(start,args.from_n),12):
            r=certificate(p[:n],0,args.budget,True,True,None,(components,capped),n>start)
            print(json.dumps({**r,'rank':rank,'target_ids':len(group)},separators=(',',':')),flush=True)
            if r['status']!='closed':break
