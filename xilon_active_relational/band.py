"""Upper Hamming envelope from exact finite intervals within symbolic groups."""
from functools import lru_cache

@lru_cache(maxsize=8192)
def maximum(lo,hi):
    if lo==hi:return lo.bit_count()
    states={(True,True):0}
    for b in range(hi.bit_length()-1,-1,-1):
        a=(lo>>b)&1;c=(hi>>b)&1;new={}
        for (tight_l,tight_h),score in states.items():
            for d in range(a if tight_l else 0,(c if tight_h else 1)+1):
                k=tight_l and d==a,tight_h and d==c
                new[k]=max(new.get(k,-1),score+d)
        states=new
    return max(states.values())

def caps(graph,j,lo,hi):
    from check_head import polys,rise_penalties
    P=polys(graph);n=len(graph);E=rise_penalties(graph,j,lo,hi)
    finite=[[q for q in range(n) if hi[q] is not None and hi[q]-lo[q]<=radius] for radius in (0,1,6,40)]
    def packed(monomials,I):
        if not I:return len(monomials)
        mask=sum(1<<i for i in I);G={}
        for m in monomials:
            x=m&mask
            a=b=0
            while x:
                k=x&-x;x-=k;i=k.bit_length()-1
                a+=lo[i];b+=hi[i]
            G.setdefault(m&~mask,[]).append((a,b))
        total=0
        for g in G.values():
            if len(g)==1:total+=1;continue
            H=max(b for a,b in g)
            if H-min(a for a,b in g)>512:total+=len(g);continue
            A=sum(1<<(H-b) for a,b in g);B=sum(1<<(H-a) for a,b in g)
            total+=min(len(g),maximum(A,B))
        return total
    W=[1]
    for i,(p,q) in enumerate(graph):
        a=int(i>=j)-int(p>=j);b=lo[i]+int(i>=j)-int(q>=j)
        cap=W[p]+W[q]
        if i+1 in (j,n):cap-=max(a,b)+1+E[i]
        elif hi[i]==lo[i] and a==b:cap-=1
        for I in finite:cap=min(cap,packed(P[i+1],I))
        W.append(cap)
    return W
