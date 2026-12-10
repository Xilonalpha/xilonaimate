"""Difference constraints on normalized values, all on an outward grid."""
from functools import lru_cache
from mantissa_grid import UNIT, floorshift, ceilshift, logfloor

@lru_cache(maxsize=256)
def solve(g,j,L,H):
    n=len(g);size=n+2;root=n+1
    bound={}
    def add(a,b,c):
        if (a,b) not in bound or c<bound[a,b]:bound[a,b]=c
    A=[UNIT<<(int(v>=j)+int(v>=n)) for v in range(n+1)]
    B=[UNIT]+[2*a for a in A[1:]]
    for v in range(1,n+1):add(v,v-1,0)
    for _ in range(2):
        for v,(l,h) in enumerate(zip(A,B)):add(root,v,h);add(v,root,-l)
        for i,(p,q) in enumerate(g):
            v=i+1
            add(p,v,ceilshift(B[q],L[i]))
            add(v,p,-floorshift(A[q],H[i]))
        E=[(a,b,c) for (a,b),c in bound.items()]
        def paths(s):
            D=[None]*size;D[s]=0
            for _ in range(size):
                changed=False
                for a,b,c in E:
                    if D[a] is not None and (D[b] is None or D[a]+c<D[b]):
                        D[b]=D[a]+c;changed=True
                if not changed:return D
            return None
        M=[paths(s) for s in range(size)]
        if any(m is None for m in M):return None
        for v in range(n+1):A[v]=-M[v][root];B[v]=M[root][v]
    low=[];high=[]
    for i,(p,q) in enumerate(g):
        v=i+1
        x=-M[v][p];y=M[p][v]
        if y<=0:return None
        low.append(max(0,-logfloor(y,A[q])))
        high.append(logfloor(B[q],x) if x>0 else None)
    return low,high

def project(g,j,lo,hi):return solve(tuple(map(tuple,g)),j,tuple(lo),tuple(hi))
def dbm_empty(g,j,lo,hi):return project(g,j,lo,hi) is None
def dbm_cut(g,j,lo,hi,high,i,z,k):
    if k!=0:return False
    R=project(g,j,lo,hi)
    if R is None:return True
    b=R[high][i];return b is not None and (z>=b if high else z<=b)
