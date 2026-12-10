"""Refine the lowest-ceiling shape candidates with affine packet bounds."""
import json
from collections import defaultdict
from pathlib import Path
from replay import inputs,unpack,tables,pending,second_pending,did_close,symmetry,bounder
from engine import replay,solve


def main(args):
    G,A,B,C,W=tables(args)
    ongoing=defaultdict(list)
    for r in unpack(args.archive):
        if r['proof'] is None:
            ongoing[r['id']].append(r)
    ranking=sorted((max(v['upper'] for v in J),len(J),i) for i,J in ongoing.items())
    chosen=ranking[args.offset:args.offset+args.count]
    for _,_,id in chosen:
        g,j=G[id]; _,sym=symmetry(g,j)
        f=bounder(g,j,args.threshold)
        aug=lambda rows,items,n:f(rows)[:2]
        targets={(r['path'],r['child']) for r in ongoing[id]}
        for path,raw in pending(g,j,A[id]):
            k=id,path
            if k in C and did_close(C[k]):t=C[k]
            else:t=B[k]
            for child,R in second_pending(g,j,raw+sym,t):
                if (path,child) not in targets:continue
                t,n=solve(g,j,args.threshold,W[id]['gaps'],args.nodes,root=R,augment=aug,guidance=True)
                st=replay(g,j,args.threshold,t,root=R,augment=aug)
                print(json.dumps(dict(id=id,path=path,child=child,proof=t,nodes=n,stats=st),separators=(',',':')),flush=True)


if __name__=='__main__':
    a=inputs()
    a.add_argument('--nodes',type=int,default=300)
    p=a.parse_args()
    if not p.archive:a.error('--archive is required')
    main(p)
