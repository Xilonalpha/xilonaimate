"""Recompute cheap two-rise bounds on transformed auxiliary heads."""
def checked(g,j,dual=False):
    n=len(g)
    if not 2<=j<n<=11 or any(not 0<=q<=p<i for i,(p,q) in enumerate(g,1)):
        raise ValueError('bad structural-head scope')
    J=(j,n)
    if not dual:
        for i,(p,q) in enumerate(g):
            if any(s>=p and t>q for s,t in g[:i]):return ['order',0]
        if g[-1][0]<j:return ['phase',0]
        W=[1]
        for v,(p,q) in enumerate(g,1):
            t=0 if v not in J else 1+int(q<j<v)+sum(g[b]==(b,b) for b in range(q+1,v))
            W.append(min(W[p]+W[q]-t,1<<(v-int(v>=j))))
        return ['weight',W[-1]] if W[-1]<=1<<(n-2) else None
    older={}
    for p,q in g:
        if max((v for k,v in older.items() if k>=p),default=-1)>q:return ['order',0]
        older[p]=max(q,older.get(p,-1))
    phases=[int(k>=j)+int(k==n) for k in range(n+1)]
    for v in J:
        if phases[v-1]>phases[g[v-1][0]]:return ['phase',0]
    D=[0]
    for i,x in enumerate(g):D.append(D[-1]+int(x==(i,i)))
    P={0:1}
    for v,(p,q) in enumerate(g,1):
        toll=1+phases[v-1]-phases[q]+D[v]-D[q+1] if v in J else 0
        P[v]=min(P[p]+P[q]-toll,2**(v-int(v>=j)))
    return ['weight',P[n]] if P[n]<=2**(n-2) else None
