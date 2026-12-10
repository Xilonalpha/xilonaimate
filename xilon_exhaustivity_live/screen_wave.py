"""Feed a deterministic proof plan to the untrusted arithmetic producer."""
import argparse
import json
from pathlib import Path
import subprocess
from union import keys  # also makes the family producer importable
from family_heads import domain
from mass import head_line


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('plan',type=Path);p.add_argument('binary',type=Path)
    p.add_argument('--nodes',type=int,default=2000)
    p.add_argument('--limit',type=int);p.add_argument('--offset',type=int,default=0)
    p.add_argument('--ranks',type=Path,help='Optional file of original plan ranks')
    p.add_argument('--chronology',action='store_true')
    p.add_argument('--rise-extra',action='store_true')
    p.add_argument('--rise-coupled',action='store_true')
    p.add_argument('--profile',choices=('ordered','colored'),default='ordered')
    p.add_argument('--shards',type=int,default=1);p.add_argument('--shard',type=int,default=0)
    a=p.parse_args()
    if a.nodes<1 or a.offset<0 or not 0<=a.shard<a.shards:p.error('invalid schedule')
    rows=[json.loads(line) for line in a.plan.open()]
    order=list(range(len(rows))) if a.ranks is None else [int(l) for l in a.ranks.open()]
    if sorted(set(order))!=order or any(not 0<=i<len(rows) for i in order):
        p.error('ranks must be unique, increasing and within the original plan')
    stop=None if a.limit is None else a.offset+a.limit
    command=[str(a.binary),str(a.nodes)]
    if a.rise_coupled:command+=['0','rise-coupled']
    elif a.rise_extra:command+=['0','rise-extra']
    elif a.chronology:command+=['0','chronology']
    with subprocess.Popen(command,text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
        for pos,i in enumerate(order[a.offset:stop]):
            if pos%a.shards!=a.shard:continue
            g,j,m=rows[i]
            g=tuple(map(tuple,g))
            proc.stdin.write(head_line(g,j,len(g),domain(g,a.profile,j)));proc.stdin.flush()
            q=json.loads(proc.stdout.readline())
            q.update(head=g,first=j,multiplicity=m,profile=a.profile,rank=i)
            print(json.dumps(q,separators=(',',':')),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')


if __name__=='__main__':main()
