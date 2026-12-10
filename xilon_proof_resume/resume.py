"""Refine only open leaves of a frozen carry-cell archive."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_proof_engine'))
from engine import replay,solve,append_split,result_from
from frontier import key as family_key,carry_cap
from cells import setup,geometry,accepts
from bands import polys
from model import cases
from strength import grow,prefix_cap


def unpack(p):
    raw=p.read_bytes()
    if raw.startswith(b'\x1f\x8b'):
        raw=gzip.decompress(raw)
    return list(map(json.loads,raw.splitlines()))


def symmetry(graph,j):
    _,items,_=setup(graph,j)
    n=len(graph); raw=set(geometry(graph,j))
    target=[Counter(i) for i in items]
    def swap_ok(a,b):
        def t(m):return m^((1<<a)|(1<<b)) if ((m>>a)^(m>>b))&1 else m
        mapped=set()
        for c,rhs in raw:
            c=list(c); c[a],c[b]=c[b],c[a]
            mapped.add((tuple(c),rhs))
        return mapped==raw and all(Counter((t(m),c,k) for m,c,k in seq)==want for seq,want in zip(items,target))
    groups=[]
    for i in range(n):
        for G in groups:
            if swap_ok(G[0],i):
                G.append(i)
                break
        else:groups.append([i])
    out=[]
    for G in groups:
        for i,k in zip(G,G[1:]):
            out.append((tuple(int(x==i)-int(x==k) for x in range(n)),0))
    return groups,out


def pending(graph,j,t):
    forms,_,K=setup(graph,j)
    stack=[('',t,geometry(graph,j))]
    while stack:
        path,p,rows=stack.pop()
        if p[0]=='pending':yield path,rows
        elif p[0]=='split':
            a,b,k,L,R=p[1:]
            l,r=append_split(rows,forms,len(graph),a,b,k)
            stack.extend(((path+'1',R,r),(path+'0',L,l)))


def augmenter(graph,j,threshold):
    P=polys(graph)
    def apply(raw,items,n):
        rows,ep,proof=grow(raw,items,n)
        if proof is None:
            v=prefix_cap(graph,j,*ep,P)
            if v<=threshold:proof=['strong-transport',v]
        return rows,proof
    return apply


def records(a):
    rows=dict((i,(g,j)) for i,g,j in cases(a.ledger,a.prior))
    old={x['id']:x['proof'] for x in unpack(a.base)}
    seeds={x['id']:x['witness']['gaps'] for x in unpack(a.witnesses)}
    if set(rows)!=set(old) or set(rows)!=set(seeds):
        raise ValueError('frontier inventories differ')
    return rows,old,seeds


def produce(a):
    rows,old,seeds=records(a)
    for k,(i,(g,j)) in enumerate(rows.items()):
        if not a.offset<=k<a.offset+a.count:continue
        groups,sym=symmetry(g,j)
        aug=augmenter(g,j,a.threshold)
        for path,raw in pending(g,j,old[i]):
            proof,nodes=solve(g,j,a.threshold,seeds[i],a.nodes,root=raw+sym,augment=aug)
            print(json.dumps(dict(id=i,path=path,proof=proof),separators=(',',':')),flush=True)


def audit(a):
    rows,old,seeds=records(a)
    certs={}
    for p in unpack(a.archive):
        key=(p['id'],p['path'])
        if key in certs:raise ValueError('duplicate replacement')
        certs[key]=p['proof']
    overlay={}
    if a.overlay:
        for p in unpack(a.overlay):
            k=(p['id'],p['path'])
            if k not in certs or k in overlay:raise ValueError('bad focused replacement')
            overlay[k]=p['proof']
    total=Counter(); focused=Counter(); focused_added=0; old_pending=0; replaced=0; closed_paths=0
    cases_proved=[]; symmetry_sizes=Counter(); family={}; root_caps_improved=0
    for i,(g,j) in rows.items():
        oldstats=replay(g,j,a.threshold,old[i])
        if 'hit' in oldstats:raise ValueError('unexpected source witness above threshold')
        groups,sym=symmetry(g,j)
        symmetry_sizes[len(sym)]+=1
        aug=augmenter(g,j,a.threshold)
        _,items,_=setup(g,j)
        raw=geometry(g,j)
        rs,ep,proof=grow(raw+sym,items,len(g))
        if proof is not None:raise ValueError('unexpected root phase impossibility')
        upper=prefix_cap(g,j,*ep)
        previous=carry_cap(g,j)
        root_caps_improved+=upper<previous
        lower,ok=result_from(g,j,seeds[i],-1)
        if not ok or not accepts(raw,seeds[i]):raise ValueError('invalid incumbent')
        lower=lower[-1]
        done=True; witnessed=False
        for path,raw in pending(g,j,old[i]):
            old_pending+=1
            if (i,path) not in certs:
                total['pending']+=1
                done=False
                continue
            p=certs.pop((i,path))
            st=replay(g,j,a.threshold,p,root=raw+sym,augment=aug)
            if (i,path) in overlay:
                q=overlay.pop((i,path))
                v=replay(g,j,a.threshold,q,root=raw+sym,augment=aug)
                focused.update(v)
                if (st.get('pending') and not v.get('pending')) or v.get('hit'):
                    p,st=q,v
                    focused_added+=1
            total.update(st); replaced+=1
            if st.get('pending'):done=False
            elif st.get('hit'):
                witnessed=True
                if p[0]=='hit':lower=max(lower,result_from(g,j,p[1],-1)[0][-1])
            else:closed_paths+=1
        if done and not witnessed:
            cases_proved.append(i)
            upper=min(upper,a.threshold)
        upper=min(upper,previous)
        if lower>upper:raise ValueError('inconsistent interval')
        k=family_key(g,j)
        f=family.setdefault(k,dict(shape=k,configurations=0,lower=0,upper=0))
        f['configurations']+=1
        f['lower']=max(f['lower'],lower)
        f['upper']=max(f['upper'],upper)
    if certs or overlay:raise ValueError('replacement is not on the old frontier')
    out=dict(registered=len(rows),threshold=a.threshold,source_pending_paths=old_pending,
             replaced_paths=replaced,closed_old_paths=closed_paths,verified_new_leaves=sum(v for k,v in total.items() if k not in ('split','pending','hit')),
             stats=dict(total),cases_proved=sorted(cases_proved),symmetry_rank_histogram=dict(symmetry_sizes),
             focused_stats=dict(focused),focused_replacements=focused_added,
             focused_sha256=hashlib.sha256(a.overlay.read_bytes()).hexdigest() if a.overlay else None,
             root_upper_bounds_improved=root_caps_improved,family_brackets=[family[k] for k in sorted(family)],
             source_sha256=hashlib.sha256(a.base.read_bytes()).hexdigest(),
             witnesses_sha256=hashlib.sha256(a.witnesses.read_bytes()).hexdigest(),
             archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest())
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,default=ROOT/'xilon_one_skip'/'root-receipt.json')
    a.add_argument('--base',type=Path,default=ROOT/'xilon_proof_engine'/'frontier-512.jsonl.gz')
    a.add_argument('--witnesses',type=Path,default=ROOT/'xilon_proof_engine'/'incumbents.jsonl.gz')
    a.add_argument('--threshold',type=int,default=512)
    a.add_argument('--offset',type=int,default=0)
    a.add_argument('--count',type=int,default=87)
    a.add_argument('--nodes',type=int,default=4)
    a.add_argument('--archive',type=Path)
    a.add_argument('--overlay',type=Path)
    p=a.parse_args()
    audit(p) if p.archive else produce(p)
