"""Generate and independently verify second-rise prefix family proofs."""
import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys
from check_head import check
from mass import head_line,ROOT
from binomial_quotient import checked_cap


@lru_cache(maxsize=2)
def mixed_checker(kind):
    sys.path.insert(0,str(ROOT/'xilon_archive_reaudit_methods'))
    try:
        if kind=='mixed_quotient':
            from mixed_quotient import checked_cap as check_mixed
        elif kind=='mantissa_quotient':
            from mantissa_quotient import checked_cap as check_mixed
        else:raise ValueError('unknown quotient checker')
        return check_mixed
    finally:
        sys.path.pop(0)


def inventory(path):
    baseline=ROOT/'xilon_exhaustivity_live'/'receipt-doublings.json'
    receipt=json.loads(baseline.read_text())
    h=hashlib.sha256()
    members=Counter()
    for line in path.open('rb'):
        h.update(line)
        g,(j,r)=json.loads(line)
        if len(g)!=11 or not 2<=j<r<=11:raise ValueError('bad family scope')
        key=tuple(map(tuple,g[:r])),j
        if not all(0<=q<=p<i for i,(p,q) in enumerate(key[0],1)):
            raise ValueError('invalid chronological parent')
        members[key]+=1
    if h.hexdigest()!=receipt['omitted_open_sha256']:
        raise ValueError('manifest not from the exact widened audit')
    return members,h.hexdigest()


def domain(g, profile='relaxed', first=None):
    # The normalized major is always the peak of its source block. If
    # noncurrent, no later doubling can intervene (otherwise its sum
    # with a no-larger minor could not exceed the current peak).
    n=len(g)
    base=[(tuple(-int(x==i) for x in range(n)),-int(p==q==i))
          for i,(p,q) in enumerate(g)]
    if profile=='relaxed':return base
    if profile not in ('ordered','colored'):raise ValueError('unknown gap profile')
    if profile=='colored' and (type(first) is not int or not 1<first<n):
        raise ValueError('colored profile requires the prescribed first rise')
    pure=[int(p==q==i) for i,(p,q) in enumerate(g)]
    for i,(p,q) in enumerate(g):
        bound=sum(pure[q+1:i+1])
        if (profile=='colored' and i+1 not in (first,n)
                and (q>=first)==(i>=first)):
            # At gap zero both terms have the current binary level,
            # so their sum would force an unprescribed rise.
            bound=max(bound,1)
        if bound>pure[i]:
            base.append((tuple(-int(x==i) for x in range(n)),-bound))
        for earlier,(a,b) in enumerate(g[:i]):
            if a>=p and b>=q:
                # Strict chronology of normalized values forces g_i < g_earlier.
                base.append((tuple(int(x==i)-int(x==earlier) for x in range(n)),-1))
    return base


def produce(a,M):
    jobs=sorted((-f,len(g),j,g) for (g,j),f in M.items()
                if a.min_length<=len(g)<=a.max_length)
    with subprocess.Popen([str(a.binary),str(a.nodes)],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for f,n,j,g in jobs[:a.limit][a.shard::a.shards]:
            proc.stdin.write(head_line(g,j,n,domain(g,a.profile,j)));proc.stdin.flush()
            q=json.loads(proc.stdout.readline())
            if q['status']!='closed':continue
            q.update(head=g,first=j,multiplicity=-f)
            if a.profile!='relaxed':q['profile']=a.profile
            print(json.dumps(q,separators=(',',':')),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')


def verify(a,M,manifest_sha):
    seen=set()
    stats=Counter()
    ncases=0
    by=Counter()
    with lzma.open(a.archive,'rt') as f:
        for line in f:
            q=json.loads(line)
            g=tuple(map(tuple,q['head']));j=q['first'];key=g,j
            if (key in seen or key not in M or M[key]!=q['multiplicity']):
                raise ValueError('wrong proof scope')
            if q['status'] in ('binomial','mixed_quotient','mantissa_quotient'):
                if q['status']=='binomial':
                    cap=checked_cap(g,j)
                else:
                    cap=mixed_checker(q['status'])(g,j)
                if type(q['cap']) is not int or q['cap']!=cap or not 0<=cap<=1<<(len(g)-2):
                    raise ValueError('incorrect binomial quotient bound')
                v={('binomial_quotient' if q['status']=='binomial' else q['status']):1}
            elif q['status']=='closed' and len(g)<11:
                v=check(g,j,len(g),q['proof'],raw=domain(g,q.get('profile','relaxed'),j))
                if sum(v.values())!=q['nodes']:raise ValueError('wrong proof size')
            else:raise ValueError('wrong proof type or extent')
            stats.update(v)
            seen.add(key)
            ncases+=M[key]
            by[len(g)]+=1
    if not seen:raise ValueError('empty proof set')
    return dict(schema='xilon.second-rise.exact.v1',manifest_sha256=manifest_sha,
                archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
                families_closed=len(seen),omitted_configurations_closed=ncases,
                omitted_still_unresolved=sum(M.values())-ncases,
                nodes=dict(stats),closed_families_by_head_length=dict(by))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    p.add_argument('--binary',type=Path)
    p.add_argument('--nodes',type=int,default=4000)
    p.add_argument('--limit',type=int,default=600)
    p.add_argument('--min-length',type=int,default=3)
    p.add_argument('--max-length',type=int,default=10)
    p.add_argument('--shards',type=int,default=1)
    p.add_argument('--shard',type=int,default=0)
    p.add_argument('--profile',choices=('relaxed','ordered','colored'),default='relaxed')
    p.add_argument('--archive',type=Path)
    a=p.parse_args()
    if not 3<=a.min_length<=a.max_length<11 or not 0<=a.shard<a.shards:
        p.error('invalid head interval or shard')
    M,h=inventory(a.manifest)
    if a.archive: print(json.dumps(verify(a,M,h),indent=2,sort_keys=True))
    elif a.binary:produce(a,M)
    else:p.error('supply --binary or --archive')
