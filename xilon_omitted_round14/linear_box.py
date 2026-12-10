"""Exact Farkas certificates for normalized-value boxes."""
from fractions import Fraction
from math import lcm

def rows(g,j,L,H):
    n=len(g);S=1<<32
    def unit(v,k=1):return [k if x==v else 0 for x in range(n+1)]
    R=[]
    for v in range(n+1):
        a=1<<(int(v>=j)+int(v>=n));b=2*a if v else 1
        R.extend(((unit(v,-S),-a*S),(unit(v,S),b*S)))
    for i,(p,q) in enumerate(g):
        v=i+1;x=unit(v,S);x[p]-=S;x[q]-=S>>min(L[i],32)
        y=unit(v,-S);y[p]+=S;y[q]+=0 if H[i] is None or H[i]>32 else S>>H[i]
        z=unit(v-1,S);z[v]-=S
        R.extend(((x,0),(y,0),(z,0)))
    return R

def check(g,j,L,H,leaf):
    if not isinstance(leaf,list) or len(leaf)!=2 or not isinstance(leaf[1],list):return False
    R=rows(g,j,L,H)
    Q=[0]*(len(g)+1);b=0;seen=set()
    for z in leaf[1]:
        if not isinstance(z,list) or len(z)!=2:return False
        i,c=z
        if type(i) is not int or type(c) is not int or i in seen or not 0<=i<len(R) or c<=0:return False
        seen.add(i);A,k=R[i];b+=c*k
        for v,a in enumerate(A):Q[v]+=c*a
    return b<0 and not any(Q)

def exact_null(C):
    M=[[Fraction(x) for x in row] for row in C];m=len(M);n=len(M[0])-1
    k=0
    for i in range(n):
        q=next((x for x in range(k,m) if M[x][i]),None)
        if q is None:return
        M[k],M[q]=M[q],M[k]
        d=M[k][i];M[k]=[u/d for u in M[k]]
        for x in range(m):
            if x!=k and (d:=M[x][i]):M[x]=[u-d*v for u,v in zip(M[x],M[k])]
        k+=1
    if any(row[-1] for row in M[n:]):return
    return [M[i][-1] for i in range(n)]

def propose(g,j,L,H):
    from scipy.optimize import linprog
    R=rows(g,j,L,H)
    A,b=zip(*R);scale=1<<32
    col=list(zip(*A))
    q=linprog([x/scale for x in b],A_eq=[[x/scale for x in z] for z in col]+[[1]*len(R)],
              b_eq=[0]*len(col)+[1],bounds=(0,None),method='highs')
    if not q.success or q.fun>=-1e-10:return
    ind=[i for i,t in enumerate(q.x) if t>1e-10]
    v=exact_null([[a[i] for i in ind]+[0] for a in col]+[[1]*len(ind)+[1]])
    if v is None or any(x<0 for x in v):return
    d=lcm(*(x.denominator for x in v))
    leaf=['linear-box',[[i,int(x*d)] for i,x in zip(ind,v) if x]]
    return leaf if check(g,j,L,H,leaf) else None
