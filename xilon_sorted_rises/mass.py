"""Mass sorted-suffix certificate production and exact replay."""
from collections import Counter,defaultdict
import argparse
import gzip
import hashlib
import itertools
import json
import lzma
from pathlib import Path
import subprocess
import sys
from sorted_rises import domain,shape
from check_head import check
from layer import ROOT,inputs,tables,trial
from engine import normalize,farkas_ok,replay


def read_records(p):
    p=Path(p)
    raw=p.read_bytes()
    if raw.startswith(b'\x1f\x8b'):raw=gzip.decompress(raw)
    if raw.startswith(b'\xfd7zXZ\x00'):raw=lzma.decompress(raw)
    for line in raw.splitlines():
        # A concurrent producer may have a trailing incomplete line.
        try:x=json.loads(line)
        except json.JSONDecodeError:
            if p.suffix in ('.gz','.xz'):raise
            continue
        yield x


def target_cases(a):
    rows,_,_,_,witnesses=tables(a)
    A=json.loads((ROOT/'xilon_sorted_rises'/'receipt.json').read_text())
    B=json.loads((ROOT/'xilon_sorted_rises'/'batch-receipt.json').read_text())
    prior=set(A['newly_proved_ids'])|set(B['newly_proved_ids'])
    old=json.loads((ROOT/'xilon_proof_engine'/'cumulative'/'receipt.json').read_text())
    bounds={i:v for i,v in old['upper_by_id'].items() if i not in prior}
    if set(rows)-prior!=set(bounds) or len(bounds)!=B['remaining']:raise ValueError('bad independent registry')
    keys=sorted(bounds,key=lambda i:(bounds[i],i))
    if a.only:
        keep=set(a.only)
        if not keep<=set(keys):raise ValueError('unknown restricted ID')
        keys=[i for i in keys if i in keep]
    for i in keys:
        g,j=rows[i]
        m,r,h,q,z=shape(g,j)
        # Sorting only gaps after the first rise also handles a short tail.
        start=max(j,r+2+z)
        if any(p!=t or q!=t for t,(p,q) in enumerate(g) if t>=start):
            raise ValueError('the suffix is not independent and pure')
        yield i,g,j,start,bounds[i],witnesses[i]['gaps']


def splitrows(n,row,axes,values,cap):
    out=row[:]
    for t,k in zip(axes,values):
        out.append((tuple(-int(i==t) for i in range(n)),-k))
        if k<cap:out.append((tuple(int(i==t) for i in range(n)),k))
    return out


def tasks(a):
    for i,g,j,start,old,seed in target_cases(a):
        if start==len(g):
            prefixes=(len(g),)
        else:
            prefixes=range(start+1,len(g)+1)
        for k in prefixes:
            G=g[:k];n=len(G)
            base=domain(G,j,start)
            if k<10 or a.coarse:
                yield (i,k,()),G,j,start,base
                continue
            r,= (t for t,(p,q) in enumerate(G) if p!=t)
            for x,y in itertools.product(range(5),repeat=2):
                box=(x,y)
                temp=splitrows(n,base,(r,r+1),box,4)
                # Proactive finite cover of the frequent hard region.
                # Zero is included even if a pure-gap constraint forbids it.
                if (x==4 and y in (0,2,3,4)) or (y==4 and x>=2):
                    for u,v in itertools.product(range(4),repeat=2):
                        yield (i,k,box+(u,v)),G,j,start,splitrows(n,temp,(0,1),(u,v),3)
                else:
                    yield (i,k,box),G,j,start,temp


def combined_tasks(a,D):
    seen=set()
    for k,g,j,s,R in tasks(a):
        if not k[2]:
            yield k,g,j,s,R
            continue
        root=k[0],k[1],()
        cert=D.get(root)
        if cert and cert['status'] in ('closed','linear','cover','engine'):
            if root not in seen:
                yield root,g,j,s,domain(g,j,s)
                seen.add(root)
        else:
            yield k,g,j,s,R


def head_line(graph,j,start,R):
    return ' '.join(map(str,(len(graph),j,start,*[p for p,q in graph],
                  *[q for p,q in graph],len(R),*(v for c,z in R for v in (*c,z)))))+'\n'


def parse_sources(paths):
    D={}
    for p0 in paths or ():
        p=Path(p0)
        if p.suffix in ('.gz','.xz'):
            rows=((r,None) for r in read_records(p))
        else:
            def scan():
                with p.open('rb') as f:
                    while True:
                        at=f.tell()
                        l=f.readline()
                        if not l or not l.endswith(b'\n'):break
                        q=l.rfind(b',"id":')
                        m=l.find(b',"proof":',0,q)
                        if m>=0 and q>=0:
                            record=json.loads(l[:m]+l[q:])
                        else:record=json.loads(l)
                        yield record,(str(p),at)
            rows=scan()
        for r,loc in rows:
            k=r['id'],r['prefix'],tuple(r['bin'])
            old=D.get(k)
            if old is None or old['status'] not in ('linear','closed','cover','engine'):
                if loc:r['_loc']=loc
                D[k]=r
    return D


def materialize(r):
    if '_loc' not in r:return r
    p,off=r['_loc']
    with open(p,'rb') as f:
        f.seek(off)
        return json.loads(f.readline())



def produce(a):
    # The producer can reuse previous exact terminal records. They are
    # never counted until the replay program validates their new cover.
    skip=parse_sources(a.skip)
    seq=[]
    for t,job in enumerate(tasks(a)):
        if t%a.shards!=a.shard:continue
        k,g,j,s,R=job
        if k in skip and skip[k]['status'] in ('closed','linear','cover','engine'):continue
        if a.retry and (k not in skip or skip[k]['status'] in ('closed','linear','cover','engine')):continue
        seq.append(job)
    # Stream jobs through one binary per shard; no enumeration over
    # exponents up to the representative bound takes place.
    with subprocess.Popen([str(a.binary),str(a.nodes)],text=True,
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=1) as proc:
        for (i,k,b),g,j,s,R in seq:
            proc.stdin.write(head_line(g,j,s,R));proc.stdin.flush()
            r=proc.stdout.readline()
            if not r:raise ValueError('producer stopped unexpectedly')
            x=json.loads(r);x.update(id=i,prefix=k,bin=b)
            print(json.dumps(x,separators=(',',':')),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')


def certified_inventory(a):
    D=parse_sources(a.sources)
    requested=Counter();done=Counter();looked=Counter();nodes=Counter();per=Counter()
    for k,g,j,s,R in combined_tasks(a,D):
        i=k[0];requested[i]+=1
        q=D.get(k)
        if q is None:continue
        looked[i]+=1;per[q['status']]+=1
        if q['status'] in ('closed','linear','cover','engine'):
            done[i]+=1;nodes[i]+=q.get('nodes',0)
    full=[i for i in requested if done[i]==requested[i]]
    full.sort(key=lambda i:(nodes[i],i))
    return D,dict(cases=len(requested),attempted_cases=len(looked),planned_slices=sum(requested.values()),
        tried_slices=sum(looked.values()),producer_closed_slices=sum(done.values()),
        complete_candidates=full,candidate_proof_nodes={i:nodes[i] for i in full},
        per_status=dict(per))


def freeze(a):
    D,r=certified_inventory(a)
    chosen=r['complete_candidates']
    if a.take is not None:chosen=chosen[:a.take]
    elif a.max_nodes is not None:
        chosen=[i for i in chosen if r['candidate_proof_nodes'][i]<=a.max_nodes]
    if not chosen:raise ValueError('no complete candidate')
    keep=set(chosen)
    with lzma.open(a.output,'wt',preset=5) as f:
        for k,_,_,_,_ in combined_tasks(a,D):
            if k[0] in keep:
                f.write(json.dumps(materialize(D[k]),separators=(',',':'))+'\n')
    print(json.dumps(dict(**r,selected=chosen,archive_size=a.output.stat().st_size),indent=2,sort_keys=True))


def interval_children(n,R,axis,cuts):
    if (type(axis) is not int or not 0<=axis<n or not cuts
        or cuts!=sorted(set(cuts)) or any(type(c) is not int or c<0 for c in cuts)):
        raise ValueError('bad cover cuts')
    row=tuple(int(i==axis) for i in range(n));neg=tuple(-x for x in row)
    start=0
    for end in [*cuts,None]:
        Q=R+[(neg,-start)]
        if end is not None:Q=Q+[(row,end)]
        yield Q
        if end is not None:start=end+1


def replay_cover(g,j,s,R,q):
    kind=q['status'];v=Counter()
    if kind=='linear':
        if not farkas_ok(normalize(R),len(g),q['multipliers']):raise ValueError('invalid linear proof')
        v['linear']+=1
    elif kind=='engine':
        T=1<<(len(g)-2)
        f=trial(g,j,T,False)
        z=replay(g,j,T,q['proof'],root=R,augment=lambda Q,I,n:f(Q)[:2])
        if z.get('pending') or z.get('hit'):raise ValueError('open engine leaf')
        v.update(z)
    elif kind=='cover':
        sub=list(interval_children(len(g),R,q['axis'],q['cuts']))
        if len(sub)!=len(q['proof']):raise ValueError('lost a subdivision branch')
        for D,p in zip(sub,q['proof']):v.update(replay_cover(g,j,s,D,p))
        v['cover']+=1
    elif kind=='closed':
        r=check(g,j,s,q['proof'],raw=R)
        if sum(r.values())!=q['nodes']:raise ValueError('bad node count')
        v.update(r)
    else:raise ValueError('only exact closures are accepted')
    return v


def audit(a):
    data={}
    for r in read_records(a.archive):
        k=r['id'],r['prefix'],tuple(r['bin'])
        if k in data:raise ValueError('duplicate slice')
        data[k]=r
    ids={k[0] for k in data}; invalid=set(ids)
    v=Counter();groups=Counter()
    scoped=ids if not a.only else set(a.only)
    if a.shards>1:
        scoped=set(sorted(scoped)[a.shard::a.shards])
    data={k:r for k,r in data.items() if k[0] in scoped}
    for k,g,j,start,R in combined_tasks(a,data.copy()):
        i=k[0]
        if i not in scoped:continue
        invalid.discard(i)
        q=data.pop(k,None)
        if q is None:raise ValueError(f'not a complete partition: {k}')
        v.update(replay_cover(g,j,start,R,q))
        groups[i]+=1
    if data or invalid&scoped:raise ValueError('proof archive outside the independent frontier')
    print(json.dumps(dict(verified_ids=sorted(groups),partitions_by_id=dict(groups),proof_stats=dict(v),
        archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest()),indent=2,sort_keys=True))


if __name__=='__main__':
    a=inputs()
    a.add_argument('--binary',type=Path)
    a.add_argument('--nodes',type=int,default=20000)
    a.add_argument('--shards',type=int,default=1)
    a.add_argument('--shard',type=int,default=0)
    a.add_argument('--skip',type=Path,nargs='+')
    a.add_argument('--retry',action='store_true')
    a.add_argument('--coarse',action='store_true')
    a.add_argument('--sources',type=Path,nargs='+')
    a.add_argument('--output',type=Path)
    a.add_argument('--take',type=int)
    a.add_argument('--max-nodes',type=int)
    a.add_argument('--only',nargs='+')
    p=a.parse_args()
    if not 0<=p.shard<p.shards:raise ValueError('bad shard')
    if p.archive:audit(p)
    elif p.sources and p.output:freeze(p)
    elif p.sources:print(json.dumps(certified_inventory(p)[1],indent=2,sort_keys=True))
    else:produce(p)
