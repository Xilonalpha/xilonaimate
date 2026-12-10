"""Independent normalized mixed-dominator quotient bounds for two-rise DAGs."""
from itertools import product
from functools import lru_cache

@lru_cache(maxsize=66000)
def topology(g):
 n=len(g); dom=[{0}]; anc=[{0}]; pure=[[]]
 must={t for t,parents in enumerate(g) if parents==(t,t)}
 gaps=[]
 for v,(p,q) in enumerate(g,1):
  dom.append((dom[p]&dom[q])|{v})
  anc.append(anc[p]|anc[q]|{v})
  pure.append([(p,1)]+[(r,m+1) for r,m in pure[p]] if p==q else [])
  gaps.append(sum(q<t<v for t in must))
 return dom,anc,pure,gaps

def quot(g,j,n,v,r,anc,pure,gaps,E,threshold):
 nodes=sorted(b for b in anc[v] if b>r)
 assert all(min(g[b-1])>=r for b in nodes)
 groups=[[b for b in nodes if E[b]==epoch] for epoch in range(E[r],E[v]+1)]
 # epsilon 1 for an initial run within each subsequent binade; epsilon 0 at root epoch.
 mx=0
 for runs in product(*([0] if k==0 else range(len(z)+1) for k,z in enumerate(groups))):
  L={r:0}
  for epoch,(group,a) in enumerate(zip(groups,runs)):
   L.update((b,epoch-int(i<a)) for i,b in enumerate(group))
  W={r:1}
  prev=r
  for b in nodes:
   p,q=g[b-1]
   delta=L[b]-L[prev]
   if delta not in (0,1):break
   if delta and L[p]<L[prev]:break
   c=1+L[prev]-L[q]+gaps[b-1] if delta else 0
   w=W[p]+W[q]-c
   for a,m in pure[b]:
    if a<r:break
    d=max(0,L[b]-L[a]-int(a!=r))
    if d>m:
     w=0;break
    w=min(w,W[a]*(1<<(m-d)))
   if w<=0:break
   W[b]=w;prev=b
  else:
   mx=max(mx,W[v])
   if mx>=threshold:return mx
 return mx

def cap(g,j):
 n=len(g); E=[int(b>=j)+int(b>=n) for b in range(n+1)]
 dom,anc,pure,gaps=topology(g);W=[1]
 for v,(p,q) in enumerate(g,1):
  c=1+E[v-1]-E[q]+gaps[v-1] if v in (j,n) else 0
  w=min(W[p]+W[q]-c,1<<(v-int(v>=j)))
  for r,m in pure[v]:
   d=max(0,E[v]-E[r]-int(r!=0))
   if d>m:return 0
   w=min(w,W[r]*(1<<(m-d)))
  for r in sorted(dom[v]-{0,v},reverse=True):
   if E[v]<=E[r]:continue
   b=quot(g,j,n,v,r,anc,pure,gaps,E,(w+W[r]-1)//W[r])
   w=min(w,W[r]*b)
   if w<=0:return 0
  if w<=0:return 0
  W.append(w)
 return W[-1]


def checked_cap(g,j):
    """Independent formulation: enumerate all possible quotient level rows."""
    from binomial_quotient import certify_auxiliary
    certify_auxiliary()
    n=len(g)
    if not 2<=j<n<=11 or any(not 0<=b<=a<v for v,(a,b) in enumerate(g,1)):
        raise ValueError('invalid two-rise topology')
    J=(j,n)
    epoch=lambda b:sum(h<=b for h in J)
    D={i for i,parents in enumerate(g) if parents==(i,i)}
    lower_gap=lambda q,b:len(D.intersection(range(q+1,b)))

    def tail_paths(i,root):
        steps=0
        while i>root:
            a,b=g[i-1]
            if a!=b:break
            i=a;steps+=1
            if i>=root:yield i,steps

    def trace(i,r):
        S=set()
        todo=[i]
        while todo:
            b=todo.pop()
            if b in S:continue
            if b<r:return None
            S.add(b)
            if b>r:todo.extend(g[b-1])
        return sorted(S) if r in S else None

    W={0:1}
    for v,(p,q) in enumerate(g,1):
        toll=1+sum(q<h<v for h in J)+lower_gap(q,v) if v in J else 0
        w=min(W[p]+W[q]-toll,1<<(v-int(v>=j)))
        for r,m in tail_paths(v,0):
            d=max(0,epoch(v)-epoch(r)-(r!=0))
            if d>m:return 0
            w=min(w,W[r]*(1<<(m-d)))
        if w<=0:return 0
        for r in range(v-1,0,-1):
            if epoch(v)==epoch(r):continue
            T=trace(v,r)
            if not T:continue
            B=0
            candidates=[b for b in T if epoch(b)!=epoch(r)]
            for mask in range(1<<len(candidates)):
                eps={b for u,b in enumerate(candidates) if mask>>u&1}
                level={b:epoch(b)-epoch(r)-int(b in eps) for b in T}
                Q={r:1}
                for prev,b in zip(T,T[1:]):
                    a,c=g[b-1]
                    rise=level[b]-level[prev]
                    if not 0<=rise<=1 or (rise and level[a]<level[prev]):break
                    q=Q[a]+Q[c]
                    if rise:q-=1+level[prev]-level[c]+lower_gap(c,b)
                    for origin,k in tail_paths(b,r):
                        low=max(0,level[b]-level[origin]-(origin!=r))
                        if low>k:q=0;break
                        q=min(q,Q[origin]*(1<<(k-low)))
                    if q<1:break
                    Q[b]=q
                else:
                    B=max(B,Q[v])
                    if W[r]*B>=w:break
            w=min(w,W[r]*B)
            if w<=0:return 0
        W[v]=w
    return W[n]
