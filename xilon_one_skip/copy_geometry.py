"""Eliminate cumulative doubling shifts by explicit difference-constraint cycles."""
from collections import Counter

def edges(p,r):
    n=len(p)
    graph=[[] for _ in range(n+1)]
    for i,q in enumerate(p):
        # B[i+1]-B[q+1] <= g[i] <= B[i+1]-B[q].
        graph[i].append((i+1,0,0))
        graph[i+1].append((q+1,i,-1))
        graph[q].append((i+1,i,1))
    graph[r+1].append((r,0,0))
    return graph

def cycles(p,r):
    n=len(p)
    graph=edges(p,r)
    out={}
    def explore(cur,start,seen,path,coef):
        for v,i,s in graph[cur]:
            step=(cur,v,i,s)
            if v==start:
                co=coef.copy()
                co[i]+=s
                t=tuple(co)
                if any(t):out.setdefault(t,path+[step])
            elif v>start and not seen>>v&1:
                co=coef.copy();co[i]+=s
                explore(v,start,seen|1<<v,path+[step],co)
    for i in range(n+1):explore(i,i,1<<i,[],[0]*n)
    return sorted(out.items(),key=lambda z:(sum(a!=0 for a in z[0]),z[0]))
