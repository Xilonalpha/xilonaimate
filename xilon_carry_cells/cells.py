"""Finite exact dyadic carry cells for the one-omission residual."""
from collections import Counter
from math import isqrt
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_motif_exact'))
from bands import polys
from model import shape

# A form (mask,offset) is offset minus the sum of the indexed gaps.
def exponent(form,g):
    mask,offset=form
    return offset-sum(v for i,v in enumerate(g) if mask>>i&1)

def setup(graph,j):
    P=polys(graph)
    items=[[(m,0,1) for m in P[k]]+[(0,t,-1)]
           for k,t in ((j-1,1),(j,1),(len(graph)-1,2),(len(graph),2))]
    items.append([(m,0,1) for m in P[-1]])
    forms=tuple(sorted({(m,c) for seq in items for m,c,_ in seq}))
    cut=max(sum(abs(w) for _,_,w in seq) for seq in items).bit_length()
    return forms,items,cut

def cell(forms,cut,g):
    e={f: exponent(f,g) for f in forms}
    order=sorted(forms,key=lambda f:(e[f],f))
    return order,[min(cut,e[b]-e[a]) for a,b in zip(order,order[1:])]

def outputs(items,order,deltas):
    canon={order[0]:0}
    k=0
    for f,d in zip(order[1:],deltas):
        k+=d
        canon[f]=k
    answer=[]
    for i,seq in enumerate(items):
        v=sum(w<<canon[m,c] for m,c,w in seq)
        answer.append((v>0)-(v<0) if i<4 else v.bit_count())
    return tuple(answer)

def geometry(graph,j):
    m,r,h,q,_=shape(graph,j)
    n=len(graph)
    rows=[]
    def row(coeff,b):
        rows.append((tuple(coeff.get(i,0) for i in range(n)),b))
    for i,(p,k) in enumerate(graph):
        row({i:-1},-int(p==k==i))
    if q==m:
        row({m:-1,r:1,**{i:1 for i in range(h+1,m)}},0)
    else:
        for i in (q,r):
            row({m:-1,i:1,**{k:1 for k in range(h+1,q)}},0)
    return rows

def inequalities(n,cut,order,deltas):
    for (a,ac),(b,bc),d in zip(order,order[1:],deltas):
        coeff=tuple(((a>>i)&1)-((b>>i)&1) for i in range(n))
        dc=bc-ac
        if d<cut:
            yield coeff,d-dc
        yield tuple(-v for v in coeff),dc-d

def rows_for(graph,j,cut,order,deltas):
    if len(deltas)!=len(order)-1 or any(type(d) is not int or not 0<=d<=cut for d in deltas):
        raise ValueError('bad cell labels')
    rows=geometry(graph,j)
    rows.extend(inequalities(len(graph),cut,order,deltas))
    A={}
    for c,b in rows:
        if any(c):
            A[c]=min(A.get(c,b),b)
        elif b<0:
            raise ValueError('constant contradiction')
    return sorted(A.items())

def accepts(rows,g):
    return all(sum(a*x for a,x in zip(c,g))<=b for c,b in rows)

def box_bound(n,B):
    # Hadamard bound on each cofactor of an n x n matrix.
    H=max(1,isqrt((n-1)**(n-1)))
    return n*(B+1)*H

def checked_representative(graph,j,g,producer):
    forms,items,K=setup(graph,j)
    order,deltas=cell(forms,K,g)
    rows=rows_for(graph,j,K,order,deltas)
    if not accepts(rows,g):
        raise ValueError('source is outside the projected geometry')
    small=producer(rows,len(graph))
    if len(small)!=len(graph) or any(type(v) is not int or v<0 for v in small):
        raise ValueError('noninteger or malformed representative')
    if not accepts(rows,small):
        raise ValueError('representative violates an exact integer row')
    return small,outputs(items,order,deltas),len(rows)
