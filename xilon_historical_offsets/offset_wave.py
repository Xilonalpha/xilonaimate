"""Close residual affine cells using exact implied offsets and disjoint refinements."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
import io
import json
import lzma
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_historical_affine'))
from affine_wave import remaining,cells,need,digest,id_digest
from symmetry import blocks
from check_head import check
from mass import head_line

def scope():
    b=io.StringIO()
    with redirect_stdout(b):remaining(None)
    rows=[json.loads(l) for l in b.getvalue().splitlines()]
    need(len(rows)==30 and sum(len(r['open_cells']) for r in rows)==55,'wrong historical remainder')
    return sorted(rows,key=lambda r:(len(r['open_cells']),r['id']))

def refinements(g,j,c):
    B=blocks(g,j)
    a0,b0=max(B,key=lambda W:(len(W),-W[0]))[:2]
    base=cells(g,j)[c]
    if c==2:
        a,b=a0,b0
        start=2
    else:
        pairs=[(a,b) for W in B for a,b in zip(W,W[1:]) if (a,b)!=(a0,b0)]
        if not pairs:return []
        a,b=pairs[0]
        start=0
    r=tuple(int(i==b)-int(i==a) for i in range(len(g)));neg=tuple(-x for x in r)
    return [base+[(r,start),(neg,-start)],base+[(r,start+1),(neg,-start-1)],base+[(neg,-start-2)]]

def produce(a):
    rows=[json.loads(l) for l in a.plan.open()]
    def launch(n):return subprocess.Popen([str(a.binary),str(n),'0','rise-offset'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    with launch(a.nodes) as direct,launch(a.fine) as fine:
        for i in range(a.shard,len(rows),a.shards):
            x=rows[i];g=tuple(map(tuple,x['graph']));j=x['first']
            for c in x['open_cells']:
                def candidate(proc,D,s):
                    proc.stdin.write(head_line(g,j,len(g),D));proc.stdin.flush()
                    r=json.loads(proc.stdout.readline());r.update(rank=i,cell=c,sub=s)
                    print(json.dumps(r,separators=(',',':')),flush=True)
                    return r['status']
                c0=candidate(direct,cells(g,j)[c],-1)
                if c0!='closed':
                    for s,D in enumerate(refinements(g,j,c)):candidate(fine,D,s)
        direct.stdin.close();fine.stdin.close()
        if direct.wait() or fine.wait():raise ValueError('producer failed')

def freeze(a):
    S=scope(); a.out.mkdir(exist_ok=True)
    seen=set();stats=defaultdict(Counter);status={}
    for k,path in enumerate(a.raw):
        with lzma.open(a.out/f'pack-{k:02}.xz','wt',preset=4) as z:
            for l in path.open():
                r=json.loads(l);i,c,s=r['rank'],r['cell'],r['sub']
                need(type(i) is int and 0<=i<len(S),'bad rank')
                x=S[i]; key=(i,c,s)
                need(c in x['open_cells'] and -1<=s<3 and key not in seen,'bad or repeated record')
                stats['root' if s==-1 else 'refined'][r['status']]+=1;seen.add(key);status[key]=r['status']
                if r['status']=='closed':
                    r['id']=x['id'];z.write(json.dumps(r,separators=(',',':'))+'\n')
    need({(i,c) for i,c,s in seen if s==-1}=={(i,c) for i,x in enumerate(S) for c in x['open_cells']},'incomplete schedule')
    finer=set()
    for i,x in enumerate(S):
        g=tuple(map(tuple,x['graph']));j=x['first']
        for c in x['open_cells']:
            if status[i,c,-1]!='closed':
                finer.update((i,c,k) for k,_ in enumerate(refinements(g,j,c)))
    need(finer=={key for key in seen if key[2]!=-1},'incomplete refinement schedule')
    return dict(search=dict(stats))

def check_pack(path,S):
    seen=set();counts=Counter()
    with lzma.open(path,'rt') as f:
        for l in f:
            r=json.loads(l);i,c,s=r['rank'],r['cell'],r['sub']
            need(type(i) is int and 0<=i<len(S) and type(c) is int and type(s) is int and -1<=s<3,'bad scope')
            x=S[i]; g=tuple(map(tuple,x['graph'])); j=x['first']
            need(c in x['open_cells'] and r['id']==x['id'] and r['status']=='closed' and (i,c,s) not in seen,'bad proof identity')
            if s==-1:D=cells(g,j)[c]
            else:
                ds=refinements(g,j,c);need(len(ds)==3,'subcover not permitted');D=ds[s]
            C=check(g,j,len(g),r['proof'],raw=D,threshold=512)
            need(sum(C.values())==r['nodes'],'wrong node count')
            counts.update(C);seen.add((i,c,s))
    return seen,dict(counts),digest(path.read_bytes())

def census(S,seen):
    closed=set()
    for i,x in enumerate(S):
        for c in x['open_cells']:
            if (i,c,-1) in seen or all((i,c,s) in seen for s in range(3)):closed.add((i,c))
    full={x['id'] for i,x in enumerate(S) if all((i,c) in closed for c in x['open_cells'])}
    left={x['id']:[c for c in x['open_cells'] if (i,c) not in closed] for i,x in enumerate(S) if x['id'] not in full}
    need(all(left.values()) and len(closed)+sum(map(len,left.values()))==sum(len(x['open_cells']) for x in S),
         'parent cell accounting mismatch')
    return closed,full,left

def replay(paths):
    S=scope();seen=set();count=Counter();hashes=[]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in [pool.submit(check_pack,p,S) for p in paths]:
            I,C,H=fut.result();need(not I&seen,'duplicate cell in packs')
            seen.update(I);count.update(C);hashes.append(H)
    closed,full,left=census(S,seen)
    return dict(schema='xilon.30.offsets.v1',initial=len(S),certified=len(full),remaining=len(left),
                prior_cells_open=55,parent_cells_closed=len(closed),parent_cells_remaining=sum(map(len,left.values())),
                proofs=len(seen),nodes=sum(count.values()),node_types=dict(count),
                new_ids_sha256=id_digest(full),remaining_ids_sha256=id_digest(left),
                remaining_by_open_cells=dict(Counter(map(len,left.values()))),archives=hashes)

def remainder():
    S=scope(); root=Path(__file__).parent
    receipt=json.loads((root/'receipt.json').read_text()); seen=set()
    for k,H in enumerate(receipt['archives']):
        b=b''.join(p.read_bytes() for p in sorted((root/'certificates').glob(f'pack-{k:02}.xz.part-*')))
        need(digest(b)==H,'wrong offset archive hash')
        for l in lzma.decompress(b).splitlines():
            r=json.loads(l);i,c,s=r['rank'],r['cell'],r['sub']
            key=(i,c,s);need(key not in seen and S[i]['id']==r['id'],'bad archived cell')
            seen.add(key)
    _,_,left=census(S,seen)
    need(id_digest(left)==receipt['remaining_ids_sha256'] and len(left)==receipt['remaining']
         and sum(map(len,left.values()))==receipt['parent_cells_remaining'],'wrong remainder')
    for i,x in enumerate(S):
        if x['id'] not in left:continue
        row=dict(x);row['open_cells']=left[x['id']]
        row['open_subcells']={c:[s for s in range(3) if (i,c,s) not in seen] for c in row['open_cells']
                              if any((i,c,s) in seen for s in range(3))}
        print(json.dumps(row,separators=(',',':')))

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    q=sub.add_parser('plan');q=sub.add_parser('remaining')
    q=sub.add_parser('produce');q.add_argument('plan',type=Path);q.add_argument('binary',type=Path)
    q.add_argument('--nodes',type=int,default=54000);q.add_argument('--fine',type=int,default=26000)
    q.add_argument('--shards',type=int,default=1);q.add_argument('--shard',type=int,default=0)
    q=sub.add_parser('freeze');q.add_argument('out',type=Path);q.add_argument('raw',nargs='+',type=Path)
    q=sub.add_parser('verify');q.add_argument('packs',nargs='+',type=Path)
    a=p.parse_args()
    if a.mode=='plan':
        for x in scope():print(json.dumps(x,separators=(',',':')))
    elif a.mode=='remaining':remainder()
    elif a.mode=='produce':
        if not 0<=a.shard<a.shards:raise ValueError('invalid shard')
        produce(a)
    else:print(json.dumps(freeze(a) if a.mode=='freeze' else replay(a.packs),indent=2,sort_keys=True))
if __name__=='__main__':main()
