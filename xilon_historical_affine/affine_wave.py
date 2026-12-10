"""Exact cells for the 83 residual historical XILONAI cases."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
import json
import lzma
from pathlib import Path
import subprocess
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_historical_priority'))
from priority import after_this_wave, need, digest, id_digest
from symmetry import blocks,canonical_domain
from mass import head_line
from check_head import check,inferred_affine

def cells(g,j):
    n=len(g);B=max(blocks(g,j),key=lambda B:(len(B),-B[0]))
    a,b=B[:2]
    r=tuple(int(i==b)-int(i==a) for i in range(n));neg=tuple(-x for x in r)
    D=canonical_domain(g,j)
    return (D+[(r,0),(neg,0)],D+[(r,1),(neg,-1)],D+[(neg,-2)])

def produce(a):
    rows=[json.loads(l) for l in a.plan.open()]
    budgets=(a.near,a.near,a.far)
    modes=(0,1,2) if a.cell is None else (a.cell,)
    for cell in modes:
        cmd=[str(a.binary),str(budgets[cell]),'0','rise-affine']
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
            for rank in range(a.shard,len(rows),a.shards):
                g,j,_=rows[rank];g=tuple(map(tuple,g)); D=cells(g,j)[cell]
                proc.stdin.write(head_line(g,j,len(g),D));proc.stdin.flush()
                r=json.loads(proc.stdout.readline())
                r.update(rank=rank,cell=cell,head=g,first=j)
                print(json.dumps(r,separators=(',',':')),flush=True)
            proc.stdin.close()
            if proc.wait():raise ValueError('producer failed')

def rawscope():
    S=after_this_wave()
    return sorted(S.items())

def freeze(a):
    S=rawscope(); a.out.mkdir(exist_ok=True)
    stats=defaultdict(Counter); seen=set()
    for k,path in enumerate(a.raw):
        with lzma.open(a.out/f'pack-{k:02}.xz','wt',preset=4) as dst:
            for l in path.open():
                r=json.loads(l)
                i,c=r['rank'],r['cell']; key=(i,c)
                need(type(i) is int and 0<=i<len(S) and type(c) is int and 0<=c<3 and key not in seen,'wrong or duplicate cell')
                ident,(g,j)=S[i]
                need(r['first']==j and tuple(map(tuple,r['head']))==g,'wrong source topology')
                seen.add(key);stats[c][r['status']]+=1
                if r['status']=='closed':
                    r['id']=ident
                    dst.write(json.dumps(r,separators=(',',':'))+'\n')
    need(len(seen)==3*len(S),'incomplete cell plan')
    return dict(cells=len(seen),statuses=dict(stats))

def check_pack(path,S):
    seen=set();counts=Counter()
    with lzma.open(path,'rt') as f:
        for l in f:
            r=json.loads(l);i,c=r['rank'],r['cell']
            need(type(i) is int and 0<=i<len(S) and type(c) is int and 0<=c<3,'wrong cell index')
            ident,(g,j)=S[i];key=(ident,c)
            need(r['id']==ident and r['first']==j and tuple(map(tuple,r['head']))==g and r['status']=='closed' and key not in seen,'bad proof identity')
            C=check(g,j,len(g),r['proof'],raw=cells(g,j)[c],threshold=512)
            need(sum(C.values())==r['nodes'],'wrong node count')
            seen.add(key);counts.update(C)
    return seen,dict(counts),digest(path.read_bytes())

def replay(a):
    S=rawscope();seen=set();count=Counter();hashes=[]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for fut in [pool.submit(check_pack,p,S) for p in a.packs]:
            I,C,H=fut.result();need(not I&seen,'duplicate cell in packs')
            seen.update(I);count.update(C);hashes.append(H)
    tally=Counter(i for i,_ in seen)
    full={i for i,n in tally.items() if n==3}
    return dict(schema='xilon.83.affine.v1',initial=len(S),certified=len(full),remaining=len(S)-len(full),
                cell_histogram=dict(sorted(Counter(c for _,c in seen).items())),
                cells_total=3*len(S),cells_certified=len(seen),nodes=sum(count.values()),node_types=dict(count),
                new_ids_sha256=id_digest(full),remaining_ids_sha256=id_digest({i for i,_ in S}-full),archives=hashes)

def remaining(a):
    S=rawscope();R=Path(__file__).parent
    receipt=json.loads((R/'receipt.json').read_text())
    seen=set()
    for k,H in enumerate(receipt['archives']):
        b=b''.join(p.read_bytes() for p in sorted((R/'certificates').glob(f'pack-{k:02}.xz.part-*')))
        need(digest(b)==H,'wrong residual archive hash')
        for line in lzma.decompress(b).splitlines():
            r=json.loads(line);i,c=r['rank'],r['cell'];key=(i,c)
            need(type(i) is int and 0<=i<len(S) and type(c) is int and 0<=c<3 and key not in seen and r['id']==S[i][0],'wrong residual cell')
            seen.add(key)
    need(len(seen)==receipt['cells_certified'],'residual cell count differs')
    left=[]
    for i,(ident,(g,j)) in enumerate(S):
        missing=[c for c in range(3) if (i,c) not in seen]
        if missing:left.append(dict(id=ident,graph=g,first=j,open_cells=missing))
    need(len(left)==receipt['remaining'] and id_digest(q['id'] for q in left)==receipt['remaining_ids_sha256'],'residual case scope differs')
    for row in left:print(json.dumps(row,separators=(',',':')))

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    q=sub.add_parser('produce');q.add_argument('plan',type=Path);q.add_argument('binary',type=Path)
    q.add_argument('--near',type=int,default=15000);q.add_argument('--far',type=int,default=38000)
    q.add_argument('--shards',type=int,default=1);q.add_argument('--shard',type=int,default=0);q.add_argument('--cell',type=int,choices=(0,1,2))
    q=sub.add_parser('freeze');q.add_argument('out',type=Path);q.add_argument('raw',nargs='+',type=Path)
    q=sub.add_parser('remaining');q=sub.add_parser('verify');q.add_argument('packs',nargs='+',type=Path)
    a=p.parse_args()
    if a.mode=='produce':
        if not 0<=a.shard<a.shards:raise ValueError('invalid shard')
        produce(a)
    elif a.mode=='remaining':remaining(a)
    else:print(json.dumps(freeze(a) if a.mode=='freeze' else replay(a),indent=2,sort_keys=True))
if __name__=='__main__':main()
