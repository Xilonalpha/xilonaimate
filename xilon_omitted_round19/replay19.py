"""Validate composable proof trees and replay each distinct exact leaf."""
import argparse,json,lzma
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scope19 import inputs,key,sha,PRIOR
from replay16 import worker as worker16,blob
from screen15 import activate_grid,phase_wave,check_head
from suffix_cover import independently as suffix_keys
from cross_scalar import check_path
from crossing import cover as rise_keys
from ordered_window17 import placements,domain
from early_terminal18 import independent as early_terminal_keys,domain as early_domain
from lift18 import independent as lift_key
from sum_copy19 import project
from cycle_copy19 import domain as cycle_domain19
from hybrid_copy19 import domain as hybrid_domain19
from borrow_window19 import domain as borrow_domain,placements as borrow_places
from shared_copy18 import targets as copy_targets,domain as copy_domain

def validate(q,k,ordinary,sorted_cells,depth=0,context=None):
    if depth>32 or key(q)!=k or q.get('status')!='closed' or type(q.get('nodes')) is not int or q['nodes']<1:
        raise ValueError('bad proof key, depth, status or size')
    g,j=k;p=q['profile'];n=len(g)
    if type(j) is not int or not 2<=j<n<=11 or any(not 0<=v<=u<i for i,(u,v) in enumerate(g,1)):
        raise ValueError('bad inner geometry')
    if p in ('sum-copy','sum-hybrid','cycle-copy'):
        sorted_cells[blob(q)]=q['nodes'];return q['nodes']
    if p in ('sorted-cell','descending-cell','shared-copy-cell','borrow-cell'):
        if context is None:raise ValueError('unjustified sorted branch')
        mode,u=context
        if p=='sorted-cell':
            v=q.get('sort')
            if not isinstance(v,list) or len(v)!=3:raise ValueError('malformed sorted branch')
            a,c,sign=v
            if mode=='sort':good=v==u
            else:good=sign==-1 and u<=a<c<=n
        elif p=='descending-cell':
            a=q.get('start')
            good=mode=='descending' and type(a) is int and u<=a<n
        elif p=='borrow-cell':
            good=mode=='borrow' and q.get('window')==u and type(q.get('mixed',False)) is bool
        else:
            good=mode=='shared' and q.get('window')==[u[0],min(u[1],n)] and type(q.get('mixed')) is bool
        if not good:raise ValueError('unjustified sorted branch')
        sorted_cells[blob(q)]=q['nodes']
        return q['nodes']
    contexts=None
    if p=='suffix-cover':
        K=suffix_keys(g,j,q['witness'])
    elif p=='scalar-chain':
        path=q.get('exchange')
        if not isinstance(path,list) or not 1<=len(path)<=512:raise ValueError('bad exchange path')
        K=[(check_path(g,j,path),j)]
    elif p=='first-relocation':
        t,J=rise_keys(g,j,q['witness'],True)
        K=[(t,k0) for k0 in J]
    elif p=='sorted-cover':
        K=[(g,k0) for k0 in placements(g,j,q['sort'])]
        contexts=('sort',q['sort'])
    elif p=='borrow-cover':
        K=[(g,k0) for k0 in borrow_places(g,j,q['window'])]
        contexts=('borrow',q['window'])
    elif p=='shared-copy-cover':
        K=copy_targets(g,j,q['window'])
        contexts=('shared',q['window'])
    elif p=='separated-lift':
        K=[lift_key(g,j,q['cuts'])]
    elif p=='terminal-early-cover':
        K=early_terminal_keys(g,j,q['start'])
        contexts=('descending',q['start'])
    else:
        ordinary[blob(q)]=q['nodes']
        return q['nodes']
    if not K or len(K)!=len(q['children']):raise ValueError('incomplete cover')
    size=sum(validate(c,k0,ordinary,sorted_cells,depth+1,contexts) for k0,c in zip(K,q['children'],strict=True))
    if size!=q['nodes']:raise ValueError('cover size mismatch')
    return size

def worker(job):
    B,S=job
    worker16(B)
    activate_grid();check_head.HEAD_PREFIX_LIMIT=80
    for b in S:
        q=json.loads(b);g,j=key(q)
        if q['profile']=='sum-copy':f=lambda g,j,z,c=False:project(g,j,c);z=None
        elif q['profile']=='cycle-copy':f=lambda g,j,z,c=False:cycle_domain19(g,j,c);z=None
        elif q['profile']=='sum-hybrid':f=hybrid_domain19;z=q['orientation']
        elif q['profile']=='borrow-cell':f=lambda g,j,w,c=False:borrow_domain(g,j,w,c,q.get('mixed',False));z=q['window']
        elif q['profile']=='descending-cell':f=early_domain;z=q['start']
        elif q['profile']=='shared-copy-cell':
            f=lambda g,j,w,c=False:copy_domain(g,j,w,q['mixed'],c);z=q['window']
        else:f=domain;z=q['sort']
        G=f(g,j,z)
        if dict(G)!=dict(f(g,j,z,True)):raise ValueError('sorted-cell implementations disagree')
        V=phase_wave.check(g,j,len(g),q['proof'],raw=G,threshold=1<<(len(g)-2))
        if sum(V.values())!=q['nodes']:raise ValueError('bad sorted-cell proof')

def check(dest,paths):
    I,d,K,P=inputs();Q={};C={};S={};X=Counter();L=Counter();Z=Counter();N=0
    for path in paths:
        with lzma.open(path,'rt') as f:
            for l in f:
                q=json.loads(l);k=key(q)
                if k not in I or k in K or type(q.get('multiplicity')) is not int or q['multiplicity']!=I[k]:raise ValueError('bad inventory key')
                if k in Q:continue
                N+=validate(q,k,C,S)
                Q[k]=json.dumps(q,separators=(',',':'))+'\n'
                X[len(k[0])]+=I[k];Z[q['profile']]+=I[k]
    B=[(0,i,[],[]) for i in range(8)]
    for p,D in enumerate((C,S)):
        for b,w in sorted(D.items(),key=lambda z:-z[1]):
            s,i,A,J=min(B,key=lambda k:k[0])
            (J if p else A).append(b);B[i]=s+w,i,A,J
    with ProcessPoolExecutor(max_workers=8) as ex:
        for fut in [ex.submit(worker,(A,J)) for _,_,A,J in B]:fut.result()
    with lzma.open(dest,'wt',preset=4) as f:
        for k,l in sorted(Q.items()):f.write(l)
    R=sorted(I.keys()-K-Q.keys())
    data=b''.join((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode() for k in R)
    for k in R:L[len(k[0])]+=I[k]
    return dict(schema='xilon.omitted.round19.exact.v1',manifest_sha256=d,prior_receipt_sha256=sha(PRIOR.read_bytes()),
                archive_sha256=sha(dest.read_bytes()),prior_open=P['remaining'],verified_new_heads=len(Q),
                verified_new_configurations=sum(X.values()),remaining=sum(L.values()),verified_cases_by_head_length=dict(X),
                remaining_cases_by_head_length=dict(L),credited_configurations_by_profile=dict(Z),
                verified_outer_nodes=N,unique_verified_children=len(C)+len(S),unique_child_nodes=sum(C.values())+sum(S.values()),
                remaining_scope_sha256=sha(data),remaining_heads=len(R))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('paths',nargs='+',type=Path);o=a.parse_args()
    print(json.dumps(check(o.out,o.paths),indent=2,sort_keys=True))
