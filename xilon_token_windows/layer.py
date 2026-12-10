"""Refine rigorously identified unresolved branches of the affine checkpoint."""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
for d in ('xilon_affine_packets','xilon_proof_resume','xilon_proof_engine'):
    sys.path.insert(0,str(ROOT/d))
from replay import inputs,unpack,tables,pending,second_pending,did_close,symmetry,bounder
from engine import replay,solve,endpoints
from cells import setup
from bands import polys
from windows import caps
from margin import richer


def checked_sources(a):
    I=json.loads((ROOT/'xilon_affine_packets'/'receipt.json').read_text())
    for name,expected in ((a.screen,I['archive_sha256']),(a.prior_deep,I['deep_sha256']),
                          (a.base,'4b336202657c992c47c1f38a9a80a6cfc17efb11bbe339f299321db20fb9dbac'),
                          (a.delta,'b0de4ada6923210b6a36f505838a950b22a268f403272f6f6419d9fd499a0053'),
                          (a.focus,'5e3563b6b5624bb011fee9da75ebd1de8a811030e651936c417b408c51270e25')):
        if hashlib.sha256(name.read_bytes()).hexdigest()!=expected:
            raise ValueError('bad frozen proof provenance')
    X={(d['id'],d['path'],d['child']):d for d in unpack(a.screen) if d['proof'] is None}
    Y={(d['id'],d['path'],d['child']):d['proof'] for d in unpack(a.prior_deep)}
    return I,X,Y


def trial(graph,j,threshold,use_margin=True):
    old=bounder(graph,j,threshold)
    P=polys(graph)
    _,items,_=setup(graph,j)
    def f(rows):
        R,p,u=old(rows)
        if p:return R,p,u
        v,reason=caps(graph,j,R,endpoints(R,len(graph)),items,P)
        cap=min(u,v)
        if cap<=threshold:return R,['strong-window',reason,v],cap
        if not use_margin:return R,None,cap
        q,why=richer(graph,j,R,endpoints(R,len(graph)),items,P)
        cap=min(cap,q)
        return R,['strong-margin',why,q] if cap<=threshold else None,cap
    return f


def frontier(a):
    G,A,B,C,W=tables(a)
    I,X,Y=checked_sources(a)
    ranked=sorted(G,key=lambda i:(I['upper_by_id'][i],i))
    if not a.ranked:ranked=list(G)
    for i in ranked[a.offset:a.offset+a.count]:
        g,j=G[i]; _,S=symmetry(g,j)
        f=trial(g,j,a.threshold,not a.window_only)
        for path,raw in pending(g,j,A[i]):
            k=i,path
            p=C[k] if k in C and did_close(C[k]) else B[k]
            for child,R in second_pending(g,j,raw+S,p):
                z=i,path,child
                if z not in X:continue
                q=Y.get(z)
                if q is not None and did_close(q):continue
                yield i,g,j,path,child,R,q,W[i]['gaps'],f


def produce(a):
    for i,g,j,p,c,R,old,seed,f in frontier(a):
        if a.nodes>0:
            aug=lambda raw,items,n:f(raw)[:2]
            if a.descend and old is not None:
                _,base,_=f(R)
                if base:
                    print(json.dumps(dict(id=i,path=p,child=c,deeper=None,tree=base),separators=(',',':')),flush=True)
                    continue
                for deeper,r in second_pending(g,j,R,old):
                    t,n=solve(g,j,a.threshold,seed,a.nodes,root=r,augment=aug,guidance=True)
                    print(json.dumps(dict(id=i,path=p,child=c,deeper=deeper,tree=t),separators=(',',':')),flush=True)
                continue
            t,n=solve(g,j,a.threshold,seed,a.nodes,root=R,augment=aug,guidance=True)
        else:
            _,t,v=f(R)
            t=t or ['pending']
        print(json.dumps(dict(id=i,path=p,child=c,deeper=None,tree=t),separators=(',',':')),flush=True)


def audit(a):
    cert={}
    for file in (a.archive,a.extra):
        if file:
            for d in unpack(file):
                k=d['id'],d['path'],d['child'],d['deeper']
                if k in cert:raise ValueError('duplicate cell certificate')
                cert[k]=d['tree']
    prior=json.loads((ROOT/'xilon_affine_packets'/'receipt.json').read_text())
    if a.fragment:
        G,*_=tables(a)
        keys=sorted(G,key=lambda k:(prior['upper_by_id'][k],k)) if a.ranked else list(G)
        selected=set(keys[a.offset:a.offset+a.count])
        cert={k:v for k,v in cert.items() if k[0] in selected}
    total=Counter(); new_upper=defaultdict(lambda:a.threshold)
    old_by_id=Counter(); open_by_id=Counter()
    for i,g,j,p,c,R,old,seed,f in frontier(a):
        old_by_id[i]+=1
        previous=trial(g,j,a.threshold,False)
        def replay_tree(tree,row):
            todo=[tree]; advanced=False
            while todo:
                leaf=todo.pop()
                if leaf[0]=='strong-margin':advanced=True;break
                if leaf[0]=='split':todo.extend(leaf[-2:])
            fun=f if advanced else previous
            return replay(g,j,a.threshold,tree,root=row,augment=lambda raw,items,n:fun(raw)[:2])
        k=(i,p,c,None)
        tree=cert.pop(k,['pending'])
        st=replay_tree(tree,R)
        if st.get('hit'):raise ValueError('threshold witness requires separate release')
        total.update(st)
        if not st.get('pending'):
            total['closed_parent_cells']+=1
            continue
        if old is not None and tree[0]=='pending':
            src=old
        else:src=tree
        more=False
        for child,Q in second_pending(g,j,R,src):
            t=cert.pop((i,p,c,child),None)
            if t:
                z=replay_tree(t,Q);total.update(z)
                if z.get('hit'):raise ValueError('threshold witness requires separate release')
                if z.get('pending'):
                    for _,D in second_pending(g,j,Q,t):
                        v=f(D)[2]
                        more|=v>a.threshold
                        new_upper[i]=max(new_upper[i],v)
            else:
                v=f(Q)[2]
                more|=v>a.threshold
                new_upper[i]=max(new_upper[i],v)
        if not more:
            total['closed_parent_cells']+=1
        else:
            open_by_id[i]+=1
    if cert:raise ValueError('certificate does not belong to this frontier')
    if not a.fragment and sum(old_by_id.values())!=prior['remaining_original_cells']:
        raise ValueError('wrong frozen cell count')
    upper={i:min(prior['upper_by_id'][i],new_upper[i]) for i in old_by_id}
    print(json.dumps(dict(source_cells=sum(old_by_id.values()),counts=dict(total),
        remaining_cells=sum(open_by_id.values()),closed_ids=sorted(i for i in old_by_id if not open_by_id[i]),
        prior_best=min(prior['upper_by_id'].values()),best_upper=min(upper.values()),upper_by_id=upper,
        improved_bounds=sum(v<prior['upper_by_id'][i] for i,v in upper.items()),
        archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
        extra_sha256=hashlib.sha256(a.extra.read_bytes()).hexdigest() if a.extra else None),indent=2,sort_keys=True))


if __name__=='__main__':
    a=inputs()
    a.add_argument('--screen',type=Path,default=ROOT/'xilon_affine_packets'/'frontier.jsonl.gz')
    a.add_argument('--prior-deep',type=Path,default=ROOT/'xilon_affine_packets'/'deep.jsonl.gz')
    a.add_argument('--extra',type=Path)
    a.add_argument('--nodes',type=int,default=0)
    a.add_argument('--descend',action='store_true')
    a.add_argument('--ranked',action='store_true')
    a.add_argument('--fragment',action='store_true')
    a.add_argument('--window-only',action='store_true')
    p=a.parse_args()
    audit(p) if p.archive else produce(p)
