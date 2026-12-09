"""Exact copy geometry for XILONAI's 87 one-omission residual cases."""
import csv
import hashlib
import json
from pathlib import Path


def cases(ledger, receipt):
    release = json.loads(receipt.read_text())
    if hashlib.sha256(ledger.read_bytes()).hexdigest() != release['source_ledger_sha256']:
        raise ValueError('bad source ledger')
    known = set(release['ids']) | set(release['previous_ids'])
    with ledger.open() as f:
        for row in csv.DictReader(f):
            if row['id'] not in known and row['statut'] != 'EXCLUS':
                a, b = row['id'].rsplit(':',1)
                yield row['id'], tuple(tuple(p) for p in json.loads(a)), int(b)+1


def shape(graph, j):
    r, = (i for i,(p,q) in enumerate(graph) if p != i)
    m = r-1
    h, q = graph[m][1], graph[r][1]
    end = r+2
    extra = end < len(graph) and graph[end] == (end, r+1)
    if not (0 <= h < q <= m < j and q in (m-1,m) and graph[r][0] == m
            and graph[r+1] == (r+1,r)
            and all(graph[i] == (i,i) for i in (*range(m),*range(end+extra,len(graph))))):
        raise ValueError('outside the diamond class')
    return m,r,h,q,extra


def min_x(g,m,h,q):
    if q==m:
        return g[m+1]+sum(g[h+1:m])
    return max(g[q],g[m+1])+sum(g[h+1:q])


def runs(graph,j,g):
    m,r,h,q,extra = shape(graph,j)
    if len(g)!=len(graph) or any(type(i) is not int or i<0 for i in g):
        raise ValueError('invalid exponent tuple')
    if any(g[i]==0 and p==q for i,(p,q) in enumerate(graph) if p==i):
        raise ValueError('zero gap at a pure latest-parent step')
    if g[m]<min_x(g,m,h,q):
        raise ValueError('invalid copy interval')
    d = [g[i] if p==q==i else 0 for i,(p,q) in enumerate(graph)]
    if q==m:
        d[m]=g[r]
    else:
        d[q]=max(g[q],g[r])
    d[h]+=max(0,g[m]-sum(d[h:m+1]))
    d[r+1]=g[r+1]
    if extra:
        d[r+2]=g[r+2]
    return d


def chain(graph,j,g):
    d=runs(graph,j,g)
    B=[0]
    for v in d:
        B.append(B[-1]+v)
    full=[1]
    A=[1]
    rises=[]
    for i,(p,q) in enumerate(graph):
        peak=A[i]
        for _ in range(d[i]):
            peak*=2
            full.append(peak)
        k=B[i+1]-g[i]-B[q]
        if not 0<=k<=d[q]:
            raise ValueError('minor source is not in its block')
        high=A[p]<<d[p]
        low=A[q]<<k
        value=high+low
        if not peak<value<2*peak or high not in full or low not in full:
            raise ValueError('not an increasing retained operation')
        if value.bit_length()!=peak.bit_length():
            rises.append(i+1)
        full.append(value)
        A.append(value)
    if rises != [j,len(graph)]:
        raise ValueError('wrong prescribed rise positions')
    if len(full)-A[-1].bit_length() != 9:
        raise ValueError('wrong small-step count')
    return full,A,rises,d
