"""Cross-check inclusions against the preceding run-profile census."""
import json
from collections import Counter
import shape_runs,first_run
from joint_runs import partitions
from pathlib import Path
from functools import lru_cache
def compare():
    X={};Y={}
    shape_runs.run(19,True,X.__setitem__)
    first_run.compute(True,11,14,Y.__setitem__)
    prior=Path(__file__).resolve().parents[1]/'xilon_omitted_reconcile'
    R=json.loads((prior/'profile-receipt.json').read_bytes())
    D=json.loads((prior/'run-certificate.json').read_bytes())['growth_table']
    from joint_runs import cap,maximal
    T={k:maximal((min(513,cap(1<<k,j+1,True)),b) for j,(_,b) in enumerate(z,1))
       for k,z in enumerate(D,1)}
    @lru_cache(maxsize=30000)
    def old(P):
        if not P:return ((1,1),)
        M={}
        for w,a in old(P[:-1]):
            for x,b in T[P[-1]]:
                q=min(513,w*x);M[q]=max(a*b,M.get(q,0))
        return maximal(M.items())
    A=Counter();N=Counter()
    def tag(t):return 'impossible' if not t else 'bounded' if t<513 else 'open'
    for f in range(12,30):
        for P in partitions(f):
            v=max((w for w,q in old(P) if q>=1<<(f+len(P)-9)),default=0)
            a,b=tag(v),tag(min(X[P],Y[P]))
            A[a]+=1;N[a+'->'+b]+=1
            if (a=='impossible' and b!='impossible') or (a=='bounded' and b=='open'):
                raise ValueError('older proof was lost')
    if dict(A)!=R['totals']:raise ValueError('older scope differs')
    return dict(schema='xilon.run-profiles.monotonic.v1',transitions=dict(N),
                old_totals=dict(A),newly_bounded=N['open->bounded'])
if __name__=='__main__':print(json.dumps(compare(),indent=2,sort_keys=True))
