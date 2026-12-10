"""Repair open slices by certified subdivisions, not exponent-wide scans."""
from collections import Counter,defaultdict
from pathlib import Path
import json
import subprocess
from mass import tasks,inputs,parse_sources,interval_children,head_line
from layer import trial
from engine import endpoints,normalize,propose
from model import shape


def hints(g,j,s,R):
    T=1<<(len(g)-2)
    f=trial(g,j,T,False)
    rows,proof,bound=f(R)
    if proof:return dict(status='engine',proof=proof,nodes=1),None
    return None,endpoints(rows,len(g))


def exact_rows(R,n):
    r=propose(normalize(R),n,True)
    if r and r[0]=='farkas':return dict(status='linear',multipliers=r[1],nodes=1)
    return None


def solve(a,g,j,s,R,ep,depth):
    direct,ep=hints(g,j,s,R)
    if direct:return direct
    if not ep:return dict(status='pending')
    if depth<2:
        direct=exact_rows(R,len(g))
        if direct:return direct
    if depth>=a.depth:
        z=subprocess.run([str(a.binary),str(a.nodes)],input=head_line(g,j,s,R),capture_output=True,check=True,text=True)
        return json.loads(z.stdout)
    lo,hi=ep
    _,skip,_,_,_=shape(g,j)
    # Try the active small pure factors first; the remaining interval is
    # always left as a full half-line, regardless of the proof budget.
    options=[i for i in range(len(g)) if hi[i]!=lo[i] and i not in (skip,skip+1)]
    if not options:
        return solve(a,g,j,s,R,ep,a.depth)
    zone=sorted(options,key=lambda i:(lo[i],i>=s,hi[i] is None,i))
    i=zone[0]
    h=lo[i]
    cuts=[h,h+1,h+2]
    if h>0:cuts.insert(0,h-1)
    if hi[i] is not None:
        cuts=[v for v in cuts if v<hi[i]]
    if not cuts:cuts=[h]
    trees=[]
    for Q in interval_children(len(g),R,i,cuts):
        t=solve(a,g,j,s,Q,ep,depth+1)
        if t['status'] not in ('linear','closed','cover','engine'):
            return dict(status='unresolved_refinement',nodes=sum(v.get('nodes',0) for v in trees)+t.get('nodes',0))
        trees.append(t)
    return dict(status='cover',axis=i,cuts=cuts,nodes=sum(v.get('nodes',0) for v in trees),proof=trees)


def main(a):
    D=parse_sources(a.sources)
    I=Counter(); bad=defaultdict(list)
    for k,g,j,s,R in tasks(a):
        if k not in D:I[k[0]]+=1
        elif D[k]['status'] not in ('linear','closed','cover','engine'):
            bad[k[0]].append((k,g,j,s,R))
    work=[]
    for i,Q in sorted(bad.items(),key=lambda z:(len(z[1]),z[0])):
        if I[i] or len(Q)>a.max_failed:continue
        work.extend(Q)
    for z,((i,k,b),g,j,s,R) in enumerate(work):
        if z%a.shards!=a.shard:continue
        q=solve(a,g,j,s,R,None,0)
        q.update(id=i,prefix=k,bin=b)
        print(json.dumps(q,separators=(',',':')),flush=True)


if __name__=='__main__':
    a=inputs()
    a.add_argument('--binary',type=Path,required=True)
    a.add_argument('--sources',type=Path,nargs='+',required=True)
    a.add_argument('--shards',type=int,default=1)
    a.add_argument('--shard',type=int,default=0)
    a.add_argument('--nodes',type=int,default=45000)
    a.add_argument('--depth',type=int,default=2)
    a.add_argument('--max-failed',type=int,default=6)
    a.add_argument('--only',nargs='+')
    a.add_argument('--coarse',action='store_true')
    main(a.parse_args())
