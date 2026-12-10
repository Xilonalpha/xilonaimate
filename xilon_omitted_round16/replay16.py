"""Verify direct and terminal module cover proofs against the frozen inventory."""
import argparse,json,lzma
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scope16 import inputs,key,sha,PRIOR
from screen15 import verify_head,replay_ten,check_head
from suffix_cover import independently
from lightweight import checked
from terminal import domain as terminal_domain
from screen15 import activate_grid,phase_wave

def blob(q):return json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()

def worker(records):
    replay_ten.activate();check_head.HEAD_PREFIX_LIMIT=80;live=False
    for b in records:
        q=json.loads(b);g,j=key(q)
        if q.get('status')!='closed':raise ValueError('unverified child')
        if q.get('profile')=='structural-head':
            x=checked(g,j);y=checked(g,j,True)
            if x is None or x!=y or x!=q.get('structural') or q.get('nodes')!=1:
                raise ValueError('wrong structural proof')
            continue
        if q.get('profile') in ('terminal-order','terminal-order-mixed'):
            if live!='grid':activate_grid();live='grid'
            M=q['profile'].endswith('-mixed')
            D=terminal_domain(g,j,mixed=M)
            if dict(D)!=dict(terminal_domain(g,j,True,M)):raise ValueError('order constraints differ')
            V=phase_wave.check(g,j,len(g),q['proof'],raw=D,threshold=1<<(len(g)-2))
            if sum(V.values())!=q['nodes']:raise ValueError('wrong terminal proof size')
            continue
        n,live=verify_head(q,g,j,live)
        if n!=q['nodes']:raise ValueError('bad child size')

def check(paths,dest):
    I,d,K,P=inputs();Q={};C={};N=0;labels=Counter()
    for path in paths:
        with lzma.open(path,'rt') as f:
            for l in f:
                q=json.loads(l);g,j=key(q);k=g,j;n=len(g)
                if k not in I or k in K or type(q['multiplicity']) is not int or I[k]!=q['multiplicity']:
                    raise ValueError('invalid outer scope')
                if k in Q:continue
                if type(q['nodes']) is not int or q['nodes']<1:raise ValueError('bad outer node count')
                if q.get('profile')=='suffix-cover':
                    if q.get('status') not in ('candidate','closed'):raise ValueError('bad suffix status')
                    D=independently(g,j,q['witness'])
                    S=q['children']
                    if len(D)!=len(S):raise ValueError('incomplete prefix cover')
                    size=0
                    for k1,child in zip(D,S,strict=True):
                        if key(child)!=k1 or type(child['nodes']) is not int or child['nodes']<1:
                            raise ValueError('wrong prefix proof')
                        size+=child['nodes'];C[blob(child)]=child['nodes']
                    if size!=q['nodes']:raise ValueError('wrong suffix cover size')
                    q['status']='closed'
                else:
                    if q.get('status')!='closed':raise ValueError('unverified direct record')
                    C[blob(q)]=q['nodes']
                Q[k]=json.dumps(q,separators=(',',':'))+'\n';N+=q['nodes'];labels[q['profile']]+=I[k]
    B=[(0,i,[]) for i in range(8)]
    for b,w in sorted(C.items(),key=lambda z:-z[1]):
        p,i,L=min(B,key=lambda z:z[0]);L.append(b);B[i]=p+w,i,L
    with ProcessPoolExecutor(max_workers=8) as ex:
        for fut in [ex.submit(worker,L) for _,_,L in B]:fut.result()
    with lzma.open(dest,'wt',preset=4) as f:
        for k,line in sorted(Q.items()):f.write(line)
    X=Counter();L=Counter()
    for k in Q:X[len(k[0])]+=I[k]
    R=sorted(I.keys()-K-Q.keys())
    for k in R:L[len(k[0])]+=I[k]
    data=b''.join((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode() for k in R)
    return dict(schema='xilon.omitted.round16.exact.v1',manifest_sha256=d,prior_receipt_sha256=sha(PRIOR.read_bytes()),
                archive_sha256=sha(dest.read_bytes()),prior_open=P['remaining'],verified_new_heads=len(Q),
                verified_new_configurations=sum(X.values()),remaining=sum(L.values()),verified_cases_by_head_length=dict(X),
                remaining_cases_by_head_length=dict(L),credited_configurations_by_profile=dict(labels),
                verified_outer_nodes=N,unique_verified_children=len(C),unique_child_nodes=sum(C.values()),
                remaining_scope_sha256=sha(data),remaining_heads=len(R))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('paths',nargs='+',type=Path);o=a.parse_args()
    print(json.dumps(check(o.paths,o.out),indent=2,sort_keys=True))
