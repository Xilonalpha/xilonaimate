"""Produce canonical-run candidates for later exact replay."""
import argparse
import json
from pathlib import Path
import subprocess
from priority import scope
from symmetry import blocks,canonical_domain
from mass import head_line

def main(a):
    rows=[json.loads(l) for l in a.plan.open()]
    R=None if a.ranks is None else set(map(int,a.ranks.read_text().split()))
    command=[str(a.binary),str(a.nodes),'0','rise-sym']
    with subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for rank,(g,j,m) in enumerate(rows):
            if rank%a.shards!=a.shard or (R is not None and rank not in R):continue
            g=tuple(map(tuple,g))
            if not blocks(g,j):continue
            proc.stdin.write(head_line(g,j,len(g),canonical_domain(g,j)));proc.stdin.flush()
            q=json.loads(proc.stdout.readline())
            q.update(head=g,first=j,multiplicity=m,profile='terminal-symmetry',rank=rank)
            print(json.dumps(q,separators=(',',':')),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path);p.add_argument('binary',type=Path)
    p.add_argument('--nodes',type=int,default=30000)
    p.add_argument('--ranks',type=Path)
    p.add_argument('--shards',type=int,default=1);p.add_argument('--shard',type=int,default=0)
    a=p.parse_args()
    if not 0<=a.shard<a.shards:p.error('bad shard')
    main(a)
