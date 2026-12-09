"""Recompute exclusion certificates by independently enumerating quotient levels."""
import csv,itertools,json,sys,zipfile
from pathlib import Path
from collections import Counter
from fractions import Fraction as F

def mantissa_bound(graph, node, mantissa, weight, diff):
    l,r=graph[node-1]
    if weight<=0:return F(0)
    a=mantissa[l]/(2**max(0,diff(l,node)))
    b=mantissa[r]/(2**max(0,diff(r,node)))
    if l!=r:
        high=max(l,r)
        need=int(graph[high]==(high,high) or graph[high]==[high,high])
        early=mantissa[high]/2**max(0,diff(high,node)+need)
        if l<r:a=min(a,early)
        else:b=min(b,early)
    Q=a+b if l!=r or l!=node-1 else F(3,2)*a
    return min(Q,2-F(1,2**(weight-1)))

def long_arm(graph, start, end, s):
    m=end-start-1
    if not 1<=m<=8:return None
    if set(graph[end-1])!={start,end-1}:return None
    if any(a!=j or b!=j for j,(a,b) in enumerate(graph[start:end-1],start)):return None
    if not 0<=s<=m+1:return 0
    if s<2:return 2**s
    if s in (m,m+1):return 2**(s-1)+1
    return max(2**(s-1)+1,2**s-(2*m-s-1))

def verify(graph, rises, trace=None):
    n=len(graph)
    must=[int(j==a==b) for j,(a,b) in enumerate(graph)]
    epoch=[sum(t<=j for t in rises) for j in range(n+1)]
    H=[1]; all_anc=[{0}]; norm=[F(1)]
    for k,(a,b) in enumerate(graph,1):
        all_anc.append(all_anc[a]|all_anc[b]|{k})
        u,v=sorted((a,b))
        form=H[a]+H[b]
        original_gap=epoch[v]-epoch[u]+sum(must[u+1:v])
        tip=epoch[k]-epoch[v]+sum(must[v+1:k])
        if tip>1:return 0
        rolls=k in rises or tip==1
        if u!=v and rolls:
            if original_gap>=H[v]:return 0
            form-=1+original_gap
        acap=long_arm(graph,0,k,k-epoch[k])
        if acap is not None:form=min(form,acap)
        if u==v:
            if epoch[k]-epoch[u]+sum(must[u+1:k])>1:return 0
            if rolls:form=max(H[u],form-2)
        anc=all_anc[k]
        s=len(anc)-1-epoch[k]-sum(must[j] for j in range(k) if j not in anc)
        if s<0:return 0
        if s<=3 or s<=9 and all(graph[j-1][0]==graph[j-1][1] for j in anc-{0}):
            form=min(form,2**s)
        mix=[j for j in range(1,k+1) if graph[j-1][0]!=graph[j-1][1]]
        if len(mix)==1 and 0<=k-epoch[k]<=9:
            t=mix[0]; older,newer=sorted(graph[t-1])
            if newer==t-1 and all(a==b==j-1 for j,(a,b) in enumerate(graph[:k],1) if j!=t):
                arm_len=t-older-1
                rises_inside=epoch[t]-epoch[older]
                costs=[arm_len+1-rises_inside]
                if older:costs.append(costs[0]+1)
                costs=[c for c in costs if 0<=c<=arm_len+1]
                if costs and all(c<2 or c<=5 and
                    (long_arm(graph,older,t,c) or (1<<20))<=1+2**(c-1) for c in costs):
                    form=min(form,2**(k-epoch[k]))
        u=mantissa_bound(graph,k,norm,form,lambda p,q:epoch[q]-epoch[p]+sum(must[p+1:q]))
        if u<1:return 0
        for root in sorted(anc-{0,k},reverse=True):
            # Closure stops at root. Reaching node 0 proves that root fails.
            visit={k}
            for j in range(k,root,-1):
                if j in visit:visit.update(graph[j-1])
            if min(visit)!=root:continue
            nodes=sorted(visit)
            prefixes={}
            for t in nodes:
                used={t}
                for j in range(t,root,-1):
                    if j in used:used.update(graph[j-1])
                prefixes[t]=(len(used)-1,sum(must[j] for j in range(root,t) if j not in used))
            om=sum(must[j] for j in range(root,k) if j not in visit)
            s=len(visit)-epoch[k]+epoch[root]-om
            if s<0:return 0
            if s<=3:form=min(form,H[root]*(2**s))

            bound=0
            for y in range(len(nodes)):
                for selection in itertools.combinations(nodes[1:],y):
                    shifted=set(selection)
                    lev={j:epoch[j]-int(j in shifted) for j in nodes}
                    upper={root:1};mantissa={root:F(1)}
                    for prev,j in zip(nodes,nodes[1:]):
                        min_rise=lev[j]-lev[prev]+sum(must[prev+1:j])
                        if min_rise>1:break
                        l,r=sorted(graph[j-1])
                        def span(p,q):return lev[q]-lev[p]+sum(must[p+1:q])
                        w=upper[l]+upper[r]
                        loss=span(r,j)
                        if loss>1:break
                        if min_rise==1 or loss==1:
                            if l!=r:
                                g=max(0,span(l,r))
                                if g>=upper[r]:break
                                w-=1+g
                            else:w=max(upper[l],w-2)
                        count,skipped=prefixes[j]
                        qsteps=count+lev[root]-lev[j]-skipped
                        if qsteps<0:break
                        if qsteps<4:w=min(w,2**qsteps)
                        path=set()
                        i=j
                        while i!=root and graph[i-1][0]==graph[i-1][1]:
                            i=graph[i-1][0];path.add(i)
                        if i==root:
                            d=len(path)-(lev[j]-lev[root])-sum(must[t] for t in range(root,j) if t not in path)
                            if d<0:break
                            if d<=9:w=min(w,2**d)
                        a=long_arm(graph,root,j,j-root-(lev[j]-lev[root]))
                        if a is not None:w=min(w,a)
                        if w<=0:break
                        v=mantissa_bound(graph,j,mantissa,w,span)
                        if v<1 or j in shifted and norm[root]*v<2:break
                        upper[j]=w;mantissa[j]=v
                    else:bound=max(bound,upper[k])
            form=min(form,H[root]*bound)
            if form<=0:return 0
        if form<=0:return 0
        H.append(form)
        if trace is not None:trace.append(form)
        norm.append(min(u,2-F(1,2**(form-1))))
    return H[-1]

