"""Resumable production; independent replay precedes every graft."""
from collections import Counter
import json
from pathlib import Path
import subprocess
from check_head import check
from mass import combined_tasks, head_line, inputs, materialize, parse_sources, ROOT
from xilon_checkpoint_core import graft, flat_box


def generate(a):
    prev = parse_sources(a.skip)
    prior = json.loads((ROOT/'xilon_sorted_rises'/'mass-receipt.json').read_text())
    complete = set(prior['newly_proved_ids'])
    closed = ('closed','linear','cover','engine')
    todo = [(k,g,j,s,R) for k,g,j,s,R in combined_tasks(a,prev)
            if k[0] not in complete and prev.get(k,{}).get('status') not in closed]
    count = Counter(k[0] for k,*_ in todo)
    todo.sort(key=lambda t:(count[t[0]],t[0], len(t[1]),t[0][2]))
    pos = 0
    with subprocess.Popen([str(a.binary),str(a.nodes),'0','checkpoint'],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE,bufsize=1) as proc:
        for index,(k,g,j,s,R) in enumerate(todo):
            if index%a.shards!=a.shard:continue
            if a.limit is not None and pos>=a.limit:break
            pos+=1
            base = head_line(g,j,s,R).rstrip()
            def produce(box):
                proc.stdin.write(base+' '+flat_box(*box)+'\n');proc.stdin.flush()
                line=proc.stdout.readline()
                if not line:raise ValueError('producer stopped unexpectedly')
                record=json.loads(line)
                if record['status'] not in ('partial','closed'):raise ValueError(record)
                return record
            old=prev.get(k,{})
            q=(materialize(old) if old.get('status')=='partial' else
               produce(((0,)*len(g),(None,)*len(g))))
            for _ in range(a.rounds):
                if q['status']=='closed':break
                leaves={}
                counts=check(g,j,s,q['proof'],raw=R,frontier=leaves)
                if sum(counts.values())!=q['nodes'] or not leaves:
                    raise ValueError('invalid checkpoint')
                for path,box in leaves.items():
                    lo,hi=box
                    if sum(lo)>1200:continue
                    nxt=produce(box)
                    q['proof']=graft(q['proof'],path,nxt['proof'])
                    q['nodes']+=nxt['nodes']-1
                leaves={}
                counts=check(g,j,s,q['proof'],raw=R,frontier=leaves)
                if sum(counts.values())!=q['nodes']:raise ValueError('invalid graft count')
                if not leaves:q['status']='closed'
            # The frozen verifier independently checks every final leaf again.
            # Keep the canonical field order used by streaming parse_sources.
            q=dict(status=q['status'],nodes=q['nodes'],proof=q['proof'],
                   id=k[0],prefix=k[1],bin=k[2])
            print(json.dumps(q,separators=(',',':')),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')


if __name__=='__main__':
    p=inputs()
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--skip',type=Path,nargs='+',required=True)
    p.add_argument('--shards',type=int,default=1)
    p.add_argument('--shard',type=int,default=0)
    p.add_argument('--rounds',type=int,default=1)
    p.add_argument('--limit',type=int)
    p.add_argument('--nodes',type=int,default=4000)
    p.add_argument('--only',nargs='+')
    p.add_argument('--coarse',action='store_true')
    a=p.parse_args()
    if not 0<=a.shard<a.shards or a.nodes<1 or a.rounds<0:raise ValueError('bad schedule')
    generate(a)
