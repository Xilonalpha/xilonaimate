"""Independent exact replay for the GMP producer. No GMP or solver is trusted."""
from collections import Counter
from functools import lru_cache
from functools import reduce
from operator import or_
import gzip
import hashlib
import json
from pathlib import Path
import sys
from sorted_rises import jobs,domain
from layer import inputs,unpack
from bands import polys,sign
from strength import tokens,mass_cap
from windows import full_atoms
from packets import Packets


def dot_except(row,lo,hi,omit=None):
    v=0
    for i,c in enumerate(row):
        if not c or i==omit:continue
        x=lo[i] if c>0 else hi[i]
        if x is None:return None
        v+=c*x
    return v


def compare(graph,k,coords,level):
    scale=sum(max(z,0) for z in coords if z is not None)
    if scale>20000:raise ValueError('replay integer width budget exceeded')
    d=1<<scale
    v=[d]
    for i,(p,q) in enumerate(graph[:k]):
        g=coords[i]
        u=0 if g is None else v[q]>>g if g>=0 else v[q]<<(-g)
        v.append(v[p]+u)
    target=d<<level
    return (v[-1]>target)-(v[-1]<target)


@lru_cache(maxsize=2048)
def packed_coefficients(support,pattern):
    fixed=sum(1<<i for i,g in enumerate(pattern) if g>=0)
    scale=sum(g for g in pattern if g>=0)
    memo={0:0}
    def ex(m):
        z=memo.get(m)
        if z is None:
            b=m&-m
            z=ex(m^b)+pattern[b.bit_length()-1]
            memo[m]=z
        return z
    out=Counter()
    for m in support:
        out[m&~fixed]+=1<<(scale-ex(m&fixed))
    return scale,tuple(out.items()),sum(v.bit_count() for v in out.values())


@lru_cache(maxsize=512)
def support_union(support):
    return reduce(or_,support,0)


def fixed_input(support,lo,hi):
    mask=support_union(support)
    return tuple(g if g==hi[i] and (mask>>i)&1 else -1 for i,g in enumerate(lo))


def atom_census(support,lo,hi):
    scale,out,_=packed_coefficients(tuple(support),fixed_input(tuple(support),lo,hi))
    memo={0:0}
    def ex(m):
        z=memo.get(m)
        if z is None:
            b=m&-m
            z=ex(m^b)+lo[b.bit_length()-1]
            memo[m]=z
        return z
    X=Counter()
    for m,v in out:
        e=-scale-ex(m)
        while v:
            b=v&-v;v-=b
            X[e+b.bit_length()-1]+=1
    return X


def carry(graph,j,lo,hi):
    w=[1];n=len(graph)
    for i,(p,q) in enumerate(graph):
        a=int(i>=j)-int(p>=j);b=lo[i]+int(i>=j)-int(q>=j)
        cap=w[p]+w[q]
        if i+1 in (j,n):cap-=max(a,b)+1
        elif hi[i]==lo[i] and a==b:cap-=1
        w.append(cap)
    return w


def rise_penalties(graph,j,lo,hi):
    """Terminal carry-only bound, with exact lower endpoints for minimal runs."""
    # All finite exponents occur at most once per monomial. One common
    # dyadic denominator therefore makes all shifts below exact.
    scale=1<<sum(g for g in hi if g is not None)
    bottom=[scale]
    output=[0]*len(graph)
    n=len(graph)
    for i,(p,q) in enumerate(graph,1):
        gap=hi[i-1]
        bottom.append(bottom[p]+(0 if gap is None else bottom[q]>>gap))
        if i not in (j,n):continue
        ep,eq=int(p>=j),int(q>=j)
        previous=int(i>j)
        d=max(previous-ep,lo[i-1]+previous-eq)
        h=1 if i==j else 2
        if (bottom[i]<<(d+1))>=((scale<<(h+d+1))+(scale<<h)):
            output[i-1]=1
    return output

def extra_rise_carry(graph,j,lo,hi):
    extra=rise_penalties(graph,j,lo,hi)
    w=[1]
    for i,(p,q) in enumerate(graph):
        a=int(i>=j)-int(p>=j);b=lo[i]+int(i>=j)-int(q>=j)
        cap=w[p]+w[q]
        if i+1 in (j,len(graph)):cap-=max(a,b)+1+extra[i]
        elif hi[i]==lo[i] and a==b:cap-=1
        w.append(cap)
    return w


HEAD_PREFIX_LIMIT=16

def head_ones(atoms,lo,level=1,demands=()):
    if not atoms:return 0
    q=max([0,min(16,lo)-2,-min(atoms)]+[min(HEAD_PREFIX_LIMIT,t)-h for h,t in demands])
    rows=sorted(atoms.items(),reverse=True)
    total=0; seen=0; cum=[]; data=[]
    for e,n in rows:
        bit=1<<(e+q)
        data.append((total,seen,bit))
        total+=bit*n;seen+=n;cum.append(total)
    from bisect import bisect_left
    cap=seen
    targets=[(1,1<<(q+level))]
    for h,t in demands:
        targets.extend((c,(1<<(h+q))-(1<<(q+h-c))) for c in range(2,min(HEAD_PREFIX_LIMIT,t)+1))
    for slots,target in targets:
        i=bisect_left(cum,target)
        if i==len(cum):return 0
        covered,bits,step=data[i]
        mintokens=bits+(target-covered+step-1)//step
        cap=min(cap,seen-mintokens+slots)
    return cap


def final_window(support,lo,hi):
    P=Packets([],lo,hi)
    X=full_atoms(P,support)
    A=Counter(u for u,l in X)
    cap=mass_cap(A,2)
    high=[]; rest=Counter()
    for u,l in X:
        if l is not None and l>=2-lo[-1]:high.append((u,1))
        else:rest[u]+=1
    used=len(high); row=high+[(2,-1)]
    if not used:return cap
    if sign(row)>=0:return min(cap,len(X)-used+1)
    for u,c in sorted(rest.items(),reverse=True):
        if sign(row+[(u,c)])>=0:
            a,b=1,c
            while a<b:
                m=(a+b)//2
                if sign(row+[(u,m)])>=0:b=m
                else:a=m+1
            return min(cap,len(X)-used-a+1)
        used+=c;row.append((u,c))
    return 0


@lru_cache(maxsize=1024)
def signed_difference(new,old):
    a=Counter(new);a.subtract(old)
    return tuple((m,c) for m,c in a.items() if c)


def chronological_upper_sign(new,old,lo,hi):
    """Sign of an exact upper bound on the consecutive normalized difference."""
    T=[]
    for m,c in signed_difference(tuple(new),tuple(old)):
        box=lo if c>0 else hi
        x=[g for i,g in enumerate(box) if m>>i&1]
        if None not in x:T.append((-sum(x),c))
    return sign(T)


def inferred_affine(D):
    if len(D)<2:raise ValueError('missing affine premise')
    (c,d),(v,e)=D[-2:]
    if type(d) is not int or not 0<=d<=3 or e!=-d or len(c)!=len(v) or any(a!=-b for a,b in zip(c,v)):
        raise ValueError('missing affine equality')
    nz=[(i,x) for i,x in enumerate(c) if x]
    if len(nz)!=2 or nz[0][1]!=-1 or nz[1][1]!=1:
        raise ValueError('invalid affine equality')
    return nz[0][0],nz[1][0],d


def relative_atoms(support,lo,hi,R):
    a,b,d=R
    if lo[a]==hi[a] or lo[b]==hi[b]:
        return atom_census(support,lo,hi)
    C=tuple((a,d) if i==b else (i,0) for i in range(len(lo)))
    return component_atoms(support,lo,hi,C)


@lru_cache(maxsize=256)
def exponent_components(D,n):
    A=difference_paths(D,n)
    if A is None:raise ValueError('inconsistent component relation')
    out=[]
    for i in range(n):
        X=[(-A[i][j],j) for j in range(n)
           if A[i][j] is not None and A[j][i] is not None and A[i][j]+A[j][i]==0]
        d,r=min(X)
        out.append((r,-d))
    return tuple(out)


@lru_cache(maxsize=256)
def component_coefficients(support,pattern,P):
    """Combine exact dyadic coefficients without depending on free lower bounds."""
    fixed={i for i,g in enumerate(pattern) if g>=0}
    scale=sum(pattern[i] for i in fixed)+sum(q for r,q in P)
    coeff={}
    for m in support:
        variables=[];q=scale
        while m:
            a=m&-m;m-=a;i=a.bit_length()-1
            r,d=P[i]
            if i in fixed:q-=pattern[i]
            else:q-=d;variables.append(r)
        k=tuple(sorted(variables));coeff[k]=coeff.get(k,0)+(1<<q)
    packed=[]
    for k,c in coeff.items():
        while c:
            bit=c&-c;c-=bit
            packed.append((k,bit.bit_length()-1-scale))
    return tuple(packed)


def component_atoms(support,lo,hi,P):
    pat=tuple(g if g==hi[i] else -1 for i,g in enumerate(lo))
    C=component_coefficients(tuple(support),pat,P)
    out=Counter()
    for k,e in C:out[e-sum(lo[i] for i in k)]+=1
    return out

def coupled_prefix(graph,j,start,lo,hi,P,strong_final=False,rise=False,relation=None,components=None):
    n=len(graph);w=[1]
    extra=rise_penalties(graph,j,lo,hi) if rise else (0,)*n
    for i,(p,q) in enumerate(graph):
        a=int(i>=j)-int(p>=j);b=lo[i]+int(i>=j)-int(q>=j)
        cap=w[p]+w[q];k=i+1
        if k in (j,n):cap-=max(a,b)+1+extra[i]
        elif hi[i]==lo[i] and a==b:cap-=1
        demands=tuple((h,lo[t-1]+h-int(graph[t-1][1]>=j)-1)
                      for t,h in ((j,1),(n,2)) if graph[t-1][0]==k)
        if k in (n,j,n-1) or k<=start or demands:
            if components:
                bins=component_atoms(P[k],lo,hi,components)
                v=sum(bins.values()) if k<j and not demands else head_ones(bins,0,2 if k==n else int(k>=j),demands)
            elif k<j and not demands:
                S=P[k];v=(sum(relative_atoms(S,lo,hi,relation).values()) if relation
                          else packed_coefficients(tuple(S),fixed_input(tuple(S),lo,hi))[2])
            else:
                bins=relative_atoms(P[k],lo,hi,relation) if relation else atom_census(P[k],lo,hi)
                v=head_ones(bins,0,2 if k==n else int(k>=j),demands)
                if k==n and strong_final and graph[-1]==(n-1,n-1):
                    v=min(v,final_window(P[k],lo,hi))
            cap=min(cap,v)
        w.append(cap)
    return w


@lru_cache(maxsize=256)
def difference_paths(D,n):
    """Shortest implied offsets, independently by n Bellman-Ford passes."""
    arcs=[]
    for row,rhs in D:
        nz=[(i,c) for i,c in enumerate(row) if c]
        if len(nz)==2 and {c for i,c in nz}=={-1,1}:
            a=next(i for i,c in nz if c==1);b=next(i for i,c in nz if c==-1)
            arcs.append((a,b,rhs))
    out=[]
    for i in range(n):
        X=[None]*n;X[i]=0;changed=False
        for _ in range(n):
            changed=False
            for a,b,w in arcs:
                if X[a] is not None and (X[b] is None or X[a]+w<X[b]):
                    X[b]=X[a]+w;changed=True
            if not changed:break
        if changed:return None
        out.append(tuple(X))
    return tuple(out)


@lru_cache(maxsize=256)
def core_polynomials(G,i):
    dom=[{0}]
    for v,(a,b) in enumerate(G,1):dom.append({v}|(dom[a]&dom[b]))
    r=max(dom[i]&dom[i+1])
    if r==0:return None
    memo={r:(0,)}
    def at(v):
        if v not in memo:
            if v<r:raise ValueError('invalid common dominator')
            a,b=G[v-1];memo[v]=at(a)+tuple(t|(1<<(v-1)) for t in at(b))
        return memo[v]
    return at(i+1),at(i)


def match_monotone(new,old,D,lo,hi):
    A=difference_paths(tuple(D),len(lo))
    if A is None:return True
    branches=signed_difference(tuple(new),tuple(old))
    P=[m for m,c in branches if c>0 for _ in range(c)]
    Q=[m for m,c in branches if c<0 for _ in range(-c)]
    if len(P)>len(Q) or len(Q)>64:return False
    def ge(a,b):
        u={i for i in range(len(lo)) if (a&~b)>>i&1}
        v=[i for i in range(len(lo)) if (b&~a)>>i&1]
        lower=0
        for y in sorted(v,key=lambda i:(hi[i] is not None,i)):
            scores=[(-A[y][x]-lo[x],-x) for x in u if A[y][x] is not None]
            best=max(scores) if scores else None
            if hi[y] is not None and (best is None or best[0]<=-hi[y]):lower-=hi[y]
            elif best is not None:
                x=-best[1];lower-=A[y][x];u.remove(x)
            else:return False
        return lower+sum(lo[x] for x in u)>=0
    E=[[j for j,b in enumerate(Q) if ge(a,b)] for a in P]
    match={}
    def augment(i,seen):
        for j in E[i]:
            if j in seen:continue
            seen.add(j)
            if j not in match or augment(match[j],seen):match[j]=i;return True
        return False
    return all(augment(i,set()) for i in range(len(P)))


def affine_chron_sign(new,old,D,lo,hi):
    P=exponent_components(tuple(D),len(lo))
    scales=[x if x==hi[i] else None for i,x in enumerate(lo)]
    common=sum(v for _,v in P)+sum(x for x in scales if x is not None)
    if common>1200:raise ValueError('signed scale too large')
    groups=Counter()
    for m,c in signed_difference(tuple(new),tuple(old)):
        e=common;key=[]
        while m:
            a=m&-m;m-=a;i=a.bit_length()-1
            r,d=P[i]
            if scales[i] is not None:e-=scales[i]
            else:key.append(r);e-=d
        groups[tuple(sorted(key))]+=c<<e
    terms=[]
    for k,c in groups.items():
        if not c:continue
        point=lo if c>0 else hi
        values=[point[i] for i in k]
        if None not in values:terms.append((-sum(values),c))
    return sign(terms)


def check(graph,j,start,proof,raw=None,strong_final=False,threshold=None,frontier=None,initial_box=None):
    n=len(graph); T=(1<<(n-2)) if threshold is None else threshold
    D=domain(graph,j,start) if raw is None else raw
    P=polys(graph)
    key=tuple(D); components=None; distance=None
    phase=((j-1,1,False),(j,1,True),(n-1,2,False),(n,2,True))
    if initial_box is None:bounds=([0]*n,[None]*n)
    else:
        lo,hi=initial_box
        if len(lo)!=n or len(hi)!=n or any(type(x) is not int or x<0 for x in lo) or any(
                y is not None and (type(y) is not int or y<x) for x,y in zip(lo,hi)):
            raise ValueError('invalid inherited box')
        bounds=(list(lo),list(hi))
    result=Counter();stack=[(*bounds,proof,())]
    while stack:
        lo,hi,p,path=stack.pop()
        trace,leaf=p
        for high,i,z,typ,k in trace:
            if type(high) is not int or high not in (0,1) or not 0<=i<n or type(z) is not int:
                raise ValueError('bad cut')
            if typ==0:
                row,b=D[k]; other=dot_except(row,lo,hi,i)
                if other is None or row[i]!=(1 if high else -1) or (z<b-other if high else z>other-b):
                    raise ValueError('row does not imply cutoff')
            elif typ==1:
                a,h,req=phase[k]
                if bool(high)!=req:raise ValueError('bad phase polarity')
                point=(lo if req else hi)[:]
                point[i]=z+1 if high else z-1
                s=compare(graph,a,point,h)
                if (s>=0 if req else s<0):raise ValueError('phase does not imply cutoff')
            elif typ==4:
                node,h,req=phase[k]
                if not start<=i<n or bool(high)!=req:raise ValueError('bad sorted phase cut')
                seen=set(D)
                for t in range(start,n-1):
                    c=tuple(int(x==t)-int(x==t+1) for x in range(n))
                    if (c,0) not in seen:raise ValueError('unproved suffix order')
                ch=(lo if req else hi)[:]
                if high:
                    for t in range(i,n):ch[t]=max(ch[t],z+1)
                else:
                    for t in range(start,i+1):ch[t]=z-1 if ch[t] is None else min(ch[t],z-1)
                s=compare(graph,node,ch,h)
                if (s>=0 if req else s<0):raise ValueError('bad sorted phase cutoff')
            elif typ==8:
                node,h,req=phase[k]
                if bool(high)!=req:raise ValueError('bad offset phase polarity')
                if distance is None:distance=difference_paths(key,n)
                A=distance
                if A is not None:
                    pt=(lo if req else hi)[:]
                    bad=False
                    for v in range(n):
                        gap=A[i][v] if req else A[v][i]
                        if gap is None:continue
                        if req:
                            pt[v]=max(lo[v],z+1-gap)
                            bad |= hi[v] is not None and pt[v]>hi[v]
                        else:
                            cand=z-1+gap
                            pt[v]=cand if hi[v] is None else min(hi[v],cand)
                            bad |= pt[v]<lo[v]
                    if not bad:
                        v=compare(graph,node,pt,h)
                        if (v>=0 if req else v<0):raise ValueError('invalid offset phase cutoff')
            elif typ==6:
                node,h,req=phase[k]
                if bool(high)!=req:raise ValueError('bad ordered phase polarity')
                rows=set(D)
                pt=(lo if req else hi)[:]
                serial=lambda v:(tuple(int(x==v)-int(x==v+1) for x in range(n)),0) in rows
                if req:
                    v=i
                    while True:
                        pt[v]=max(pt[v],z+1)
                        if v==n-1 or not serial(v):break
                        v+=1
                else:
                    v=i
                    while True:
                        pt[v]=z-1 if pt[v] is None else min(pt[v],z-1)
                        if v==0 or not serial(v-1):break
                        v-=1
                s=compare(graph,node,pt,h)
                if (s>=0 if req else s<0):raise ValueError('invalid ordered phase cutoff')
            elif typ in (2,3,5,7,9):
                if typ==9 and components is None:components=exponent_components(key,n)
                p0,q=graph[-1]
                w=carry(graph,j,lo,hi) if typ==2 else coupled_prefix(graph,j,start,lo,hi,P,strong_final,rise=(typ in (5,7,9)),relation=inferred_affine(D) if typ==7 else None,components=components if typ==9 else None)
                B=w[p0]+w[q]-T-2-int(q<j)
                if not high or i!=n-1 or z<B:raise ValueError('last-gap cutoff too strong')
            else:raise ValueError('unknown cutoff')
            if high:
                if hi[i] is not None and hi[i]<=z:raise ValueError('redundant upper cut')
                hi[i]=z
            else:
                if lo[i]>=z:raise ValueError('redundant lower cut')
                lo[i]=z
        tag=leaf if isinstance(leaf,str) else leaf[0]
        if tag=='empty':
            good=any(v is not None and lo[i]>v for i,v in enumerate(hi))
        elif tag=='row':
            r,b=D[leaf[1]];x=dot_except(r,lo,hi)
            good=x is not None and x>b
        elif tag=='diff-cycle':
            good=difference_paths(tuple(D),n) is None
        elif tag=='phase':
            x,h,req=phase[leaf[1]]
            v=compare(graph,x,lo if req else hi,h)
            good=v<0 if req else v>=0
        elif tag in ('chron-core','chron-match','chron-affine'):
            i=leaf[1]
            good=False
            if type(i) is int and 0<=i<n and graph[i][0]!=i:
                pq=core_polynomials(tuple(graph),i)
                if pq is not None:
                    good=(chronological_upper_sign(*pq,lo,hi)<=0 if tag=='chron-core'
                          else affine_chron_sign(*pq,D,lo,hi)<=0 if tag=='chron-affine'
                          else match_monotone(*pq,D,lo,hi))
        elif tag=='chron':
            i=leaf[1]
            good=(type(i) is int and 0<=i<n and graph[i][0]!=i
                  and chronological_upper_sign(P[i+1],P[i],lo,hi)<=0)
        elif tag=='carry':
            w=carry(graph,j,lo,hi);good=min(w)<=0 or w[-1]<=T
        elif tag=='rise-extra':
            w=extra_rise_carry(graph,j,lo,hi);good=min(w)<=0 or w[-1]<=T
        elif tag in ('prefix','rise-prefix','rel-prefix','matrix-prefix'):
            if tag=='matrix-prefix' and components is None:components=exponent_components(key,n)
            w=coupled_prefix(graph,j,start,lo,hi,P,strong_final,rise=(tag!='prefix'),relation=inferred_affine(D) if tag=='rel-prefix' else None,components=components if tag=='matrix-prefix' else None);good=min(w)<=0 or w[-1]<=T
        elif tag in ('packed','mass'):
            M=atom_census(P[-1],lo,hi); W=sum(M.values())
            if tag=='packed':good=W<=T
            else:
                L=[];k=W-T
                for e,c in sorted(M.items(),reverse=True):
                    u=min(k,c);k-=u
                    if u:L.append((e,u))
                    if k<=0:break
                good=W>T and sign(L+[(2,-1)])<0
        elif tag=='split':
            _,a,t,L,R=leaf
            good=0<=a<n and t>=lo[a] and (hi[a] is None or t<hi[a])
            upper=hi[:];upper[a]=t
            lower=lo[:];lower[a]=t+1
            stack.extend(((lo,upper,L,path+(0,) if frontier is not None else ()),
                          (lower,hi,R,path+(1,) if frontier is not None else ())))
        elif tag=='pending' and leaf=='pending' and frontier is not None:
            frontier[path]=(tuple(lo),tuple(hi))
            good=True
        else:raise ValueError('unknown proof leaf')
        if not good:raise ValueError(f'bad arithmetic at {tag}')
        result[tag]+=1
    return result


def audit(a):
    rows={}
    for x in unpack(a.archive):
        key=x['id'],x['prefix']
        if key in rows:raise ValueError('duplicate proof')
        rows[key]=x
    by=Counter(); need=Counter(); stats=Counter(); counts=Counter()
    for i,g,j,end,k,s in jobs(a):
        if not a.length:need[i]+=1
        q=rows.pop((i,k),None)
        if q is None:continue
        counts[q['status']]+=1
        if q['status']!='closed':continue
        natural=1<<(k-2)
        limit=q.get('threshold',natural)
        if type(limit) is not int or limit>natural or (a.strict and limit!=natural-1):
            raise ValueError('wrong prefix threshold')
        v=check(g[:k],j,end,q['proof'],threshold=limit)
        if sum(v.values())!=q['nodes']:raise ValueError('node count mismatch')
        stats.update(v);by[i]+=1
    if rows:raise ValueError('unknown cells')
    return dict(counts=dict(counts),proof_nodes=dict(stats),closed_prefixes=sum(by.values()),
        closed_cases=sorted(i for i,v in need.items() if by[i]==v),
        closed_prefixes_per_case=dict(by),
        archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest())


if __name__=='__main__':
    a=inputs()
    a.add_argument('--length',type=int)
    a.add_argument('--strict',action='store_true')
    p=a.parse_args()
    print(json.dumps(audit(p),indent=2,sort_keys=True))
