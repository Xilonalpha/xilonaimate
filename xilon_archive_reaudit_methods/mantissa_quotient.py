"""Independent normalized mixed-dominator quotient bounds for two-rise DAGs."""
from itertools import product
from functools import lru_cache
from fractions import Fraction
def shift(e): return Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)
def max_mant(w): return 2-shift(1-w)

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

def quot(g,j,n,v,r,anc,pure,gaps,E,M,threshold):
 nodes=sorted(b for b in anc[v] if b>r)
 assert all(min(g[b-1])>=r for b in nodes)
 groups=[[b for b in nodes if E[b]==epoch] for epoch in range(E[r],E[v]+1)]
 # epsilon 1 for an initial run within each subsequent binade; epsilon 0 at root epoch.
 mx=0
 for runs in product(*([0] if k==0 else range(len(z)+1) for k,z in enumerate(groups))):
  L={r:0}
  for epoch,(group,a) in enumerate(zip(groups,runs)):
   L.update((b,epoch-int(i<a)) for i,b in enumerate(group))
  W={r:1}; T={r:Fraction(1)}
  prev=r
  for b in nodes:
   p,q=g[b-1]
   delta=L[b]-L[prev]
   if delta not in (0,1):break
   if delta and L[p]<L[prev]:break
   c=L[b]-L[q]+gaps[b-1] if L[p]<L[b] else 0
   w=W[p]+W[q]-c
   for a,m in pure[b]:
    if a<r:break
    d=max(0,L[b]-L[a]-int(a!=r))
    if d>m:
     w=0;break
    w=min(w,W[a]*(1<<(m-d)))
   if w<=0:break
   up=min(max_mant(w),T[p]*shift(L[p]-L[b])+T[q]*shift(L[q]-L[b]-gaps[b-1]))
   if up<1:break
   eps=E[b]-E[r]-L[b]
   if eps and M[r]*up<2:break
   if not eps:up=min(up,M[b])
   T[b]=up;W[b]=w;prev=b
  else:
   mx=max(mx,W[v])
   if mx>=threshold:return mx
 return mx

def cap(g,j):
 n=len(g); E=[int(b>=j)+int(b>=n) for b in range(n+1)]
 dom,anc,pure,gaps=topology(g);W=[1];M=[Fraction(1)]
 for v,(p,q) in enumerate(g,1):
  c=E[v]-E[q]+gaps[v-1] if E[p]<E[v] else 0
  w=min(W[p]+W[q]-c,1<<(v-int(v>=j)))
  for r,m in pure[v]:
   d=max(0,E[v]-E[r]-int(r!=0))
   if d>m:return 0
   w=min(w,W[r]*(1<<(m-d)))
  if w<=0:return 0
  m=min(max_mant(w),M[p]*shift(E[p]-E[v])+M[q]*shift(E[q]-E[v]-gaps[v-1]))
  if m<1:return 0
  M.append(m)
  for r in sorted(dom[v]-{0,v},reverse=True):
   if E[v]<=E[r]:continue
   b=quot(g,j,n,v,r,anc,pure,gaps,E,M,(w+W[r]-1)//W[r])
   w=min(w,W[r]*b)
   if w<=0:return 0
  if w<=0:return 0
  M[v]=min(M[v],max_mant(w))
  W.append(w)
 return W[-1]



def checked_cap(g,j):
    """Exact checker using rational division and Boolean quotient-level profiles."""
    from binomial_quotient import certify_auxiliary
    certify_auxiliary()
    n=len(g)
    if not 2<=j<n<=11 or any(not 0<=b<=a<v for v,(a,b) in enumerate(g,1)):
        raise ValueError('invalid two-rise topology')
    events=(j,n)
    E=lambda v:sum(h<=v for h in events)
    forced={u for u,p in enumerate(g) if p==(u,u)}
    def lower(q,v):return len(forced & set(range(q+1,v)))
    def mant(w):
        return Fraction((1<<w)-1,1<<(w-1))
    def ratio(a,b):
        return Fraction(1<<a,1<<b) if min(a,b)>=0 else (Fraction(1,1<<(b-a)) if a<b else Fraction(1<<(a-b)))
    def tails(v,r):
        m=0
        while v>r:
            p,q=g[v-1]
            if p!=q:return
            v=p;m+=1
            if v>=r:yield v,m
    def stopped(v,r):
        remaining=[v]; seen=set()
        while remaining:
            a=remaining.pop()
            if a<r:return []
            if a not in seen and a!=r:remaining.extend(g[a-1])
            seen.add(a)
        return sorted(seen) if r in seen else []
    W={0:1}; M={0:Fraction(1)}
    for v,(p,q) in enumerate(g,1):
        toll=E(v)-E(q)+lower(q,v) if E(p)<E(v) else 0
        w=min(W[p]+W[q]-toll,2**(v-int(v>=j)))
        for r,k in tails(v,0):
            d=max(0,E(v)-E(r)-int(r>0))
            if d>k:return 0
            w=min(w,W[r]*(1<<(k-d)))
        if w<1:return 0
        M[v]=min(mant(w),M[p]*ratio(E(p),E(v))+M[q]*ratio(E(q),E(v)+lower(q,v)))
        if M[v]<1:return 0
        for r in range(v-1,0,-1):
            if E(r)==E(v):continue
            order=stopped(v,r)
            if not order:continue
            C=[b for b in order if E(b)>E(r)]
            B=0
            for mask in range(1<<len(C)):
                cut={b for a,b in enumerate(C) if mask>>a&1}
                h={b:E(b)-E(r)-int(b in cut) for b in order}
                Q={r:1}; T={r:Fraction(1)}
                for prev,b in zip(order,order[1:]):
                    a,c=g[b-1]
                    rise=h[b]-h[prev]
                    if not 0<=rise<=1 or (rise and h[a]<h[prev]):break
                    ton=h[b]-h[c]+lower(c,b) if h[a]<h[b] else 0
                    qb=Q[a]+Q[c]-ton
                    for y,k in tails(b,r):
                        low=max(0,h[b]-h[y]-int(y>r))
                        if low>k:qb=0;break
                        qb=min(qb,Q[y]*2**(k-low))
                    if qb<=0:break
                    up=min(mant(qb),T[a]*ratio(h[a],h[b])+T[c]*ratio(h[c],h[b]+lower(c,b)))
                    if up<1:break
                    if b in cut:
                        if M[r]*up<2:break
                    else:
                        up=min(up,M[b])
                    Q[b]=qb;T[b]=up
                else:
                    B=max(B,Q[v])
                    if B*W[r]>=w:break
            w=min(w,W[r]*B)
            if w<=0:return 0
        M[v]=min(M[v],mant(w))
        W[v]=w
    return W[n]
