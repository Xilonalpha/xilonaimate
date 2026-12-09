"""Reproducible threshold runs and per-algebraic-family maximum brackets."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
from collections import Counter
import sys
from engine import replay,solve,result_from
from model import cases,shape,min_x
from cells import accepts,geometry


def key(graph,j):
    m,r,h,q,z=shape(graph,j)
    return (q-h,m-q,int(z))


def carry_cap(graph,j):
    # A rising bit forces a chain of carries from at or below the
    # lower leading bit of the operands up to the new leading bit.
    m,r,h,q,_=shape(graph,j)
    g=[int(i==p==k) for i,(p,k) in enumerate(graph)]
    g[m]=min_x(g,m,h,q)
    w=[1]
    for i,(p,k) in enumerate(graph):
        loss=0
        if i+1 in (j,len(graph)):
            loss=1+max(int(i>=j)-int(p>=j),g[i]+int(i>=j)-int(k>=j))
        w.append(w[p]+w[k]-loss)
    return w[-1]


def registry(a):
    rows={i:(g,j) for i,g,j in cases(a.ledger,a.prior)}
    raw=a.witnesses.read_bytes()
    if raw.startswith(b'\x1f\x8b'):
        raw=gzip.decompress(raw)
    seeds={d['id']:d['witness'] for d in map(json.loads,raw.splitlines())}
    if set(rows)!=set(seeds):raise ValueError('wrong witness inventory')
    return rows,seeds


def exact_maximum(graph,j,seed):
    """Unbudgeted exact maximum, with a threshold proof at each decision."""
    value,valid=result_from(graph,j,seed,-1)
    if not valid or not accepts(geometry(graph,j),seed):
        raise ValueError('bad starting witness')
    lo=value[-1]; hi=carry_cap(graph,j)
    attempts=[]
    while lo<hi:
        t=(lo+hi)//2
        proof,n=solve(graph,j,t,seed)
        stats=replay(graph,j,t,proof)
        if 'pending' in stats:raise ValueError('uncertified maximum search')
        attempts.append(dict(threshold=t,proof=proof,nodes=n))
        if proof[0]=='hit':
            seed=proof[1]
            lo=result_from(graph,j,seed,-1)[0][-1]
        else:
            hi=t
    return lo,seed,attempts


def check_maximum(graph,j,record):
    w=record['witness']
    ans,ok=result_from(graph,j,w,-1)
    if (len(w)!=len(graph) or any(type(x) is not int for x in w)
            or not accepts(geometry(graph,j),w) or not ok or ans[-1]!=record['maximum']):
        raise ValueError('bad maximum witness')
    upper=carry_cap(graph,j)
    for a in record['proofs']:
        p=a['proof']; t=a['threshold']
        stats=replay(graph,j,t,p)
        if stats.get('pending'):
            raise ValueError('maximum proof is incomplete')
        if not stats.get('hit'):
            upper=min(upper,t)
    if upper!=ans[-1]:
        raise ValueError('claimed maximum has no matching global upper bound')
    return upper


def maximize_family(rows,seeds,shape):
    members=[]
    for ident,(g,j) in rows.items():
        if key(g,j)!=shape:continue
        value,seed,proofs=exact_maximum(g,j,seeds[ident]['gaps'])
        rec=dict(id=ident,maximum=value,witness=seed,proofs=proofs)
        check_maximum(g,j,rec)
        members.append(rec)
    if not members:raise ValueError('unknown algebraic family')
    return dict(shape=shape,maximum=max(c['maximum'] for c in members),members=members)



def produce(a):
    rows,seeds=registry(a)
    for k,(ident,(graph,j)) in enumerate(rows.items()):
        if k<a.offset or k>=a.offset+a.count:continue
        proof,nodes=solve(graph,j,a.threshold,seeds[ident]['gaps'],a.nodes or None)
        print(json.dumps(dict(id=ident,proof=proof,nodes=nodes),separators=(',',':')),flush=True)


def audit(a):
    rows,seeds=registry(a)
    archive=a.archive.read_bytes()
    raw=gzip.decompress(archive) if archive.startswith(b'\x1f\x8b') else archive
    certs={}
    totals=Counter()
    for line in raw.splitlines():
        p=json.loads(line)
        if p['id'] not in rows or p['id'] in certs:
            raise ValueError('unknown or duplicate input ID')
        g,j=rows[p['id']]
        stats=replay(g,j,a.threshold,p['proof'])
        certs[p['id']]=(p['proof'],stats)
        totals.update(stats)
    fam={}
    for ident,(g,j) in rows.items():
        w=seeds[ident]['gaps']
        if not accepts(geometry(g,j),w):raise ValueError('invalid initial witness geometry')
        value,ok=result_from(g,j,w,-1)
        if not ok:raise ValueError('invalid initial witness phase')
        lower=value[-1]; upper=carry_cap(g,j)
        if ident in certs:
            proof,s=certs[ident]
            if proof[0]=='hit':
                lower=max(lower,result_from(g,j,proof[1],-1)[0][-1])
            elif not s.get('pending'):
                upper=min(upper,a.threshold)
        if lower>upper:raise ValueError('upper/lower contradiction')
        k=key(g,j)
        entry=fam.setdefault(k,dict(shape=k,configurations=0,lower=0,upper=0))
        entry['configurations']+=1
        entry['lower']=max(entry['lower'],lower)
        entry['upper']=max(entry['upper'],upper)
    out=dict(registered=len(rows),processed=len(certs),threshold=a.threshold,
             fully_proved_at_threshold=sum(not s.get('pending') and p[0]!='hit' for p,s in certs.values()),
             certified_above_threshold=sum(p[0]=='hit' for p,s in certs.values()),
             proof_stats=dict(totals),family_maximum_brackets=[fam[k] for k in sorted(fam)],
             exact_maxima_proved=sum(f['lower']==f['upper'] for f in fam.values()),
             archive_sha256=hashlib.sha256(archive).hexdigest())
    print(json.dumps(out,indent=2,sort_keys=True))


if __name__=='__main__':
    sys.setrecursionlimit(30000)
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--ledger',type=Path,required=True)
    p.add_argument('--prior',type=Path,required=True)
    p.add_argument('--witnesses',type=Path,required=True)
    p.add_argument('--threshold',type=int,default=512)
    p.add_argument('--nodes',type=int,default=100)
    p.add_argument('--count',type=int,default=87)
    p.add_argument('--offset',type=int,default=0)
    p.add_argument('--archive',type=Path)
    p.add_argument('--maximize',type=int,help='zero-based ID order, exhaustive and unbudgeted')
    p.add_argument('--maximize-family',nargs=3,type=int,help='three integer coordinates from the family receipt')
    p.add_argument('--check-family',type=Path,help='exact replay of a completed --maximize-family proof')
    a=p.parse_args()
    if a.check_family:
        rows,seeds=registry(a); rec=json.loads(a.check_family.read_text())
        shape=tuple(rec['shape'])
        want={i for i,(g,j) in rows.items() if key(g,j)==shape}
        actual=[p['id'] for p in rec['members']]
        if not want or len(actual)!=len(want) or set(actual)!=want:
            raise ValueError('family membership differs')
        v=max(check_maximum(*rows[p['id']],p) for p in rec['members'])
        if v!=rec['maximum']:raise ValueError('wrong family maximum')
        print(v)
    elif a.maximize_family is not None:
        print(json.dumps(maximize_family(*registry(a),tuple(a.maximize_family))))
    elif a.maximize is not None:
        rows,seeds=registry(a)
        ident=list(rows)[a.maximize]
        g,j=rows[ident]
        value,seed,proofs=exact_maximum(g,j,seeds[ident]['gaps'])
        print(json.dumps(dict(id=ident,maximum=value,witness=seed,proofs=proofs)))
    elif a.archive:audit(a)
    else:produce(a)
