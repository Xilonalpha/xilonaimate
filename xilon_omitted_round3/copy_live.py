"""Exact independent Bellman--Ford replay of physical-copy box cuts."""
import inspect
from functools import lru_cache
@lru_cache(maxsize=16384)
def signature(g):
    n=len(g);zero={v for i,(p,q) in enumerate(g) for v in range(p+1,i+1)}
    A=[]
    for i,(p,q) in enumerate(g):
        A.append((i+1,i,-int(p==q==i)))
        if i in zero:A.append((i,i+1,0))
    return A

def edges(g,L,H):
    A=list(signature(tuple(map(tuple,g))))
    for i,(p,q) in enumerate(g):
        if H[i] is not None:A.append((q+1,i+1,H[i]))
        A.append((i+1,q,-L[i]))
    return A
def path(A,n,src=None):
    D=[0]*n if src is None else [None]*n
    if src is not None:D[src]=0
    for _ in range(n):
        change=False
        for a,b,w in A:
            if D[a] is not None and (D[b] is None or D[a]+w<D[b]):
                D[b]=D[a]+w;change=True
        if not change:return D
    return None

def physical_cycle(g,L,H):return path(edges(g,L,H),len(g)+1) is None

def physical_cut(g,L,H,high,i,z,k):
    if k!=0:return False
    q=g[i][1]
    src,t=(q,i+1) if high else (i+1,q+1)
    D=path(edges(g,L,H),len(g)+1,src)
    if D is None:return True # reachable negative cycle implies infeasible window system
    a=D[t]
    return a is not None and (z>=a if high else z<=-a)

def activate():
    import replay_ten
    ns=dict(vars(replay_ten),physical_cycle=physical_cycle,physical_cut=physical_cut)
    s=inspect.getsource(replay_ten.activate)
    hook="    exec(compile(text,"
    if s.count(hook)!=1:raise ValueError('wrong checker extension source')
    insert="""    text=text.replace("            elif typ==1:", "            elif typ==10:\\n                if not physical_cut(graph,lo,hi,high,i,z,k):raise ValueError('invalid physical copy cut')\\n            elif typ==1:")
    text=text.replace("        elif tag=='diff-cycle':", "        elif tag=='physical-cycle':\\n            good=physical_cycle(graph,lo,hi)\\n        elif tag=='diff-cycle':")
    ns.update(physical_cut=physical_cut,physical_cycle=physical_cycle)
"""
    exec(compile(s.replace(hook,insert+hook),'copy geometry replay','exec'),ns)
    ns['activate']()
