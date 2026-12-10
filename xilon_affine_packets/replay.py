"""Reopen the frozen second frontier without changing any source archive."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
for p in ('xilon_proof_resume','xilon_proof_engine'):
    sys.path.insert(0,str(ROOT/p))
from resume import unpack,symmetry,pending,augmenter
from engine import replay,append_split,result_from,solve
from frontier import key,carry_cap
from cells import accepts,geometry,setup
from model import cases
from bands import polys
from strength import grow,prefix_cap
from packets import packet_bound


def did_close(tree):
    stack=[tree]
    while stack:
        p=stack.pop()
        if p[0] in ('pending','hit'):return False
        if p[0]=='split':stack.extend(p[-2:])
    return True


def tables(a):
    rows=dict((i,(g,j)) for i,g,j in cases(a.ledger,a.prior))
    original={x['id']:x['proof'] for x in unpack(a.base)}
    delta={(x['id'],x['path']):x['proof'] for x in unpack(a.delta)}
    focus={(x['id'],x['path']):x['proof'] for x in unpack(a.focus)}
    witnesses={x['id']:x['witness'] for x in unpack(a.witnesses)}
    if set(rows)!=set(original) or set(rows)!=set(witnesses) or not set(focus)<=set(delta):
        raise ValueError('prior archive scope differs')
    return rows,original,delta,focus,witnesses


def second_pending(graph,j,raw,p):
    forms,_,_=setup(graph,j)
    stack=[('',raw,p)]
    while stack:
        key,R,p=stack.pop()
        if p[0]=='pending':yield key,R
        elif p[0]=='split':
            a,b,k,L,S=p[1:]
            r,s=append_split(R,forms,len(graph),a,b,k)
            stack.extend(((key+'1',s,S),(key+'0',r,L)))


def bounder(graph,j,threshold):
    P=polys(graph)
    _,items,_=setup(graph,j)
    def f(raw):
        rows,ep,proof=grow(raw,items,len(graph))
        if proof is not None:return rows,proof,0
        cap=prefix_cap(graph,j,*ep,P)
        if cap<=threshold:return rows,['strong-transport',cap],cap
        t=packet_bound(graph,j,items,rows,*ep,P)
        if t:
            if t[0]!='strong-affine-weight':return rows,t,0
            cap=min(cap,t[1])
            if cap<=threshold:return rows,t,cap
        return rows,None,cap
    return f


def run(a):
    G,A,B,C,W=tables(a)
    recorded={}
    deep={}
    for path,table in ((a.archive,recorded),(a.deep,deep)):
        if path:
            for r in unpack(path):
                node=(r['id'],r['path'],r['child'])
                if node in table:raise ValueError('duplicate replacement')
                table[node]=r
    pending_count=0; closed_count=0; caps=Counter(); close_types=Counter(); one_row_caps=0
    proven=[]; groups={}; unresolved=Counter()
    for seq,(id,(graph,j)) in enumerate(G.items()):
        if not a.offset<=seq<a.offset+a.count:continue
        _,S=symmetry(graph,j)
        f=bounder(graph,j,a.threshold)
        aug=lambda R,I,n: f(R)[:2]
        _,items,_=setup(graph,j)
        P=polys(graph)
        def row_cap(raw,cap):
            rows,ep,pr=grow(raw,items,len(graph))
            if pr:return 0
            q=packet_bound(graph,j,items,rows,*ep,P,row_strength=True)
            if q is None:return cap
            return min(cap,q[1]) if q[0]=='strong-affine-weight' else 0
        earlier=augmenter(graph,j,a.threshold)
        limit=a.threshold
        nopen=0
        if a.archive:
            st=replay(graph,j,a.threshold,A[id])
            if 'hit' in st:raise ValueError('unexpected prior hit')
        for path,raw in pending(graph,j,A[id]):
            key0=id,path
            if key0 not in B:raise ValueError('missing old refinement')
            p=B[key0]
            if a.archive:
                st=replay(graph,j,a.threshold,p,root=raw+S,augment=earlier)
                if 'hit' in st:raise ValueError('unexpected first-stage hit')
            if key0 in C:
                q=C[key0]
                if a.archive:
                    st=replay(graph,j,a.threshold,q,root=raw+S,augment=earlier)
                    if 'hit' in st:raise ValueError('unexpected focus hit')
                if did_close(q):p=q
            for child,R in second_pending(graph,j,raw+S,p):
                pending_count+=1
                _,proof,cap=f(R)
                k=id,path,child
                if a.archive:
                    got=recorded.pop(k,None)
                    if got is None or got.get('proof')!=proof or got.get('upper')!=cap:
                        raise ValueError('changed arithmetic certificate')
                else:
                    print(json.dumps(dict(id=id,path=path,child=child,proof=proof,upper=cap),separators=(',',':')),flush=True)
                if proof:
                    closed_count+=1;close_types[proof[0]]+=1
                elif k in deep:
                    t=deep.pop(k)['proof']
                    st=replay(graph,j,a.threshold,t,root=R,augment=aug)
                    if 'hit' in st:raise ValueError('unexpected deep threshold hit')
                    if st.get('pending'):
                        refined=max([a.threshold]+[f(D)[2] for _,D in second_pending(graph,j,R,t)])
                        adj=row_cap(R,cap)
                        one_row_caps+=adj<cap
                        if adj<=a.threshold:
                            closed_count+=1;close_types['one-row-envelope']+=1
                        else:
                            limit=max(min(refined,adj),limit);nopen+=1
                    else:
                        closed_count+=1;close_types['deep-tree']+=1
                else:
                    adj=row_cap(R,cap) if a.archive else cap
                    one_row_caps+=adj<cap
                    if adj<=a.threshold:
                        closed_count+=1;close_types['one-row-envelope']+=1
                    else:
                        limit=max(adj,limit);nopen+=1
        limit=min(limit,carry_cap(graph,j),f(geometry(graph,j)+S)[2])
        if nopen==0:proven.append(id)
        unresolved[id]=nopen
        if a.archive:
            v,ok=result_from(graph,j,W[id]['gaps'],-1)
            if not ok or not accepts(geometry(graph,j),W[id]['gaps']) or v[-1]>limit:
                raise ValueError('impossible bracket')
            g=key(graph,j)
            F=groups.setdefault(g,dict(shape=g,cases=0,lower=0,upper=0))
            F['cases']+=1
            F['lower']=max(F['lower'],v[-1]);F['upper']=max(F['upper'],limit)
            caps[id]=limit
    if recorded or deep:raise ValueError('unknown refinement path')
    if a.archive:
        print(json.dumps(dict(prior_pending=pending_count,closed=closed_count,by_type=dict(close_types),
            one_row_caps_improved=one_row_caps,remaining_original_cells=pending_count-closed_count,fully_proved_ids=sorted(proven),
            family_brackets=[groups[k] for k in sorted(groups)],upper_by_id=dict(caps),
            archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
            deep_sha256=hashlib.sha256(a.deep.read_bytes()).hexdigest() if a.deep else None),indent=2,sort_keys=True))


def inputs():
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,default=ROOT/'xilon_one_skip'/'root-receipt.json')
    a.add_argument('--base',type=Path,default=ROOT/'xilon_proof_engine'/'frontier-512.jsonl.gz')
    a.add_argument('--delta',type=Path,default=ROOT/'xilon_proof_resume'/'delta.jsonl.gz')
    a.add_argument('--focus',type=Path,default=ROOT/'xilon_proof_resume'/'focused.jsonl.gz')
    a.add_argument('--witnesses',type=Path,default=ROOT/'xilon_proof_resume'/'lifted-witnesses.jsonl.gz')
    a.add_argument('--archive',type=Path)
    a.add_argument('--deep',type=Path)
    a.add_argument('--offset',type=int,default=0)
    a.add_argument('--count',type=int,default=87)
    a.add_argument('--threshold',type=int,default=512)
    return a


if __name__=='__main__':run(inputs().parse_args())
