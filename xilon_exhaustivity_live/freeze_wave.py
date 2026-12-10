"""Freeze prioritized producer records without confusing them for proofs."""
import argparse
from collections import Counter
import hashlib
import json
import lzma
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path);p.add_argument('output',type=Path)
    p.add_argument('streams',type=Path,nargs='+')
    p.add_argument('--nodes-per-archive',type=int,default=300000)
    p.add_argument('--total-nodes',type=int,default=1800000)
    a=p.parse_args()
    if min(a.nodes_per_archive,a.total_nodes)<1:p.error('budget must be positive')
    raw=a.plan.read_bytes()
    plan=[json.loads(line) for line in raw.splitlines()]
    status={};found={}
    for stream in a.streams:
        with stream.open() as f:
            while True:
                off=f.tell();line=f.readline()
                if not line.endswith('\n'):break
                x=json.loads(line);i=x['rank']
                if not 0<=i<len(plan) or [x['head'],x['first'],x['multiplicity']]!=plan[i]:
                    raise ValueError('producer record outside declared plan')
                if i in status:raise ValueError('duplicate producer record')
                status[i]=x['status']
                if x['status']=='closed':found[i]=(x['nodes'],stream,off)
    groups=[];curr=[];count=0;total=0
    for i,(n,stream,off) in sorted(found.items()):
        if total+n>a.total_nodes:continue
        if curr and count+n>a.nodes_per_archive:
            groups.append(curr);curr=[];count=0
        curr.append((stream,off));count+=n;total+=n
    if curr:groups.append(curr)
    if not groups:raise ValueError('no candidate archive')
    a.output.mkdir(parents=True,exist_ok=True)
    for k,group in enumerate(groups):
        with lzma.open(a.output/f'pack-{k:02}.xz','xt',preset=5) as w:
            for stream,off in group:
                with stream.open() as f:f.seek(off);w.write(f.readline())
    print(json.dumps(dict(schema='xilon.screen.snapshot.v1',plan_sha256=hashlib.sha256(raw).hexdigest(),
        planned=len(plan),attempted=len(status),producer_status=dict(Counter(status.values())),
        archived_candidate_heads=sum(map(len,groups)),candidate_nodes=total,archives=len(groups)),
        sort_keys=True,indent=2))


if __name__=='__main__':main()
