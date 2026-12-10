"""Generate and independently replay latest-parent second-rise head covers."""
import argparse
from collections import Counter
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_sorted_rises'))
from mass import head_line
from check_head import check


def geometry(graph):
    n=len(graph); R=[]
    if any(p!=i or not 0<=q<=i for i,(p,q) in enumerate(graph)):
        raise ValueError('head not latest-parent')
    for i,(_,q) in enumerate(graph):
        R.append((tuple(-int(i==b) for b in range(n)),-int(i==q)))
        if q<i:
            R.append((tuple(int(q<b<i and graph[b][1]==b)-int(b==i)
                            for b in range(n)),0))
    return R


def carrier(manifest, receipt):
    h=hashlib.sha256(); C=Counter()
    for line in manifest.open('rb'):
        h.update(line)
        g,(j,r)=json.loads(line)
        C[tuple(map(tuple,g[:r])),j]+=1
    if h.hexdigest()!=receipt['omitted_open_sha256']:
        raise ValueError('bad input manifest digest')
    return C


def produce(a,C):
    jobs=sorted(((g,j) for g,j in C if len(g)<=a.max_head and
                 all(p==i for i,(p,q) in enumerate(g))),
                 key=lambda x:(-C[x],len(x[0]),x))
    with subprocess.Popen([str(a.binary),str(a.nodes)],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=1) as proc:
        for t,(g,j) in enumerate(jobs[a.offset:a.offset+a.take]):
            if t%a.shards!=a.shard: continue
            R=geometry(g)
            proc.stdin.write(head_line(g,j,len(g),R));proc.stdin.flush()
            s=proc.stdout.readline()
            if not s:raise ValueError('producer stopped unexpectedly')
            row=json.loads(s)
            if row['status']=='closed':
                print(json.dumps(dict(g=g,j=j,proof=row['proof']),separators=(',',':')),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer crashed')


def audit(a,C):
    found=set(); counts=Counter()
    for line in lzma.open(a.archive,'rt'):
        r=json.loads(line)
        g,j=tuple(map(tuple,r['g'])),r['j']
        if (g,j) in found or (g,j) not in C:
            raise ValueError('duplicate or unknown inventory head')
        found.add((g,j));n=len(g)
        counts.update(check(g,j,n,r['proof'],raw=geometry(g),strong_final=True))
    if counts.get('pending'): raise ValueError('unresolved proof leaf')
    return dict(schema='xilon.verified-head-inventory.v1',heads=len(found),
                omitted_candidates_closed=sum(C[k] for k in found),
                verified_proof_stats=dict(counts),
                archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest())


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('receipt',type=Path)
    p.add_argument('--binary',type=Path);p.add_argument('--archive',type=Path)
    p.add_argument('--nodes',type=int,default=3000);p.add_argument('--max-head',type=int,default=8)
    p.add_argument('--take',type=int,default=120);p.add_argument('--offset',type=int,default=0)
    p.add_argument('--shards',type=int,default=1);p.add_argument('--shard',type=int,default=0)
    a=p.parse_args()
    x=carrier(a.manifest,json.loads(a.receipt.read_text()))
    if a.archive is not None:print(json.dumps(audit(a,x),indent=2,sort_keys=True))
    else:produce(a,x)
