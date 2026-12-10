"""Independently replay terminal largest-factor-last symmetry."""
import argparse,json,lzma
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_historical_frontier'))
from frontier_wave import scope,need,digest,id_digest,pack
from family_heads import domain
from check_head import check
from mass import head_line

def suffix(g,j):
    n=len(g);a=n
    while a>j and g[a-1]==(a-1,a-1):a-=1
    return tuple(range(a,n))

def terminal_modules(g,j):
    n=len(g);i=n
    units=[];trinomials=[]
    while i>j:
        if g[i-1]==(i-1,i-1):
            units.append(i-1);i-=1
        elif i-2>=j and g[i-1]==(i-1,i-2) and g[i-2]==(i-2,i-2):
            trinomials.append((i-2,i-1));i-=2
        else:break
    return tuple(reversed(units)),tuple(reversed(trinomials))


def module_model(g,j):
    B,T=terminal_modules(g,j);n=len(g)
    need(len(B)>=2 and B[-1]==n-1 and T,'nontrivial terminal module chain required')
    moved=set(B)|{u for pair in T for u in pair}
    D=[(c,b) for c,b in domain(g,'colored',j) if not any(c[i] for i in moved)]
    for i in sorted(moved):D.append((tuple(-int(x==i) for x in range(n)),-1))
    for a,b in tuple(zip(B,B[1:]))+T:
        D.append((tuple(int(x==b)-int(x==a) for x in range(n)),0))
    return D


def arms(g,j,B):
    # Edge at index v creates U_(v+1) from U_v. The only later use
    # of U_(v+1) is a pure multiplication at index w.
    uses={v:[] for v in range(len(g))}
    for t,pair in enumerate(g):
        for v in set(pair):uses[v].append(t)
    out=[];taken=set(B)
    for v in range(j-1):
        if g[v]!=(v,v) or len(uses[v+1])!=1:continue
        w=uses[v+1][0]
        if w<=v+1 or w>=j-1 or g[w]!=(v+1,v+1):continue
        if {v,w}&taken:continue
        out.append((v,w));taken.update((v,w))
    return tuple(out)


def diamond_model(g,j):
    from symmetry import canonical_domain
    B=suffix(g,j);n=len(g);A=arms(g,j,B)
    need(len(B)>=2 and A,'nontrivial sortable arm required')
    moved=set(B)|{u for pair in A for u in pair}
    D=[(c,b) for c,b in canonical_domain(g,j) if not any(c[i] for i in moved)]
    for i in sorted(moved):D.append((tuple(-int(x==i) for x in range(n)),-1))
    for a,b in tuple(zip(B,B[1:]))+A:
        D.append((tuple(int(x==b)-int(x==a) for x in range(n)),0))
    return D


def model(g,j):
    B=suffix(g,j);n=len(g)
    need(len(B)>=2 and B[-1]==n-1,'terminal run required')
    D=[(c,b) for c,b in domain(g,'colored',j) if not any(c[i] for i in B)]
    for i in B:D.append((tuple(-int(x==i) for x in range(n)),-1))
    # Descending exponents place the largest positive binomial factor last.
    for a,b in zip(B,B[1:]):
        D.append((tuple(int(x==b)-int(x==a) for x in range(n)),0))
    return D

def current():
    S=scope()
    P={x['id'] for x in S if len(x['open_cells'])==1}
    base=ROOT/'xilon_historical_frontier'/'extensions'
    B=b''.join(p.read_bytes() for p in sorted(base.glob('base.xz.part-*')))
    index=json.loads((base/'receipt.json').read_text())
    need(digest(B)==index['base_archive'],'previous extension archive differs')
    Q={json.loads(r)['id'] for r in lzma.decompress(B).splitlines()}
    need(len(Q)==index['certified'] and id_digest(Q)==index['new_ids_sha256'] and not Q&P,'previous extension scope differs')
    R={x['id']:(tuple(map(tuple,x['graph'])),x['first']) for x in S if x['id'] not in Q|P}
    need(len(R)==13 and id_digest(R)==index['remaining_ids_sha256'],'wrong residual historical scope')
    return R

def produce(a):
    rows=[json.loads(l) for l in a.plan.open()]
    allowed=None if a.ranks is None else set(map(int,a.ranks.read_text().split()))
    cmd=[str(a.binary),str(a.nodes),'0','rise-frontier-long' if a.long else 'rise-offset']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for i in range(a.shard,len(rows),a.shards):
            if allowed is not None and i not in allowed:continue
            x=rows[i];g=tuple(map(tuple,x['graph']));j=x['first']
            D=diamond_model(g,j) if a.diamond else module_model(g,j) if a.modules else model(g,j)
            line=head_line(g,j,len(g),D)
            if a.long:
                from frontier_wave import flat_box
                line=line.rstrip()+' '+flat_box((0,)*len(g),(None,)*len(g))+'\n'
            proc.stdin.write(line);proc.stdin.flush()
            r=json.loads(proc.stdout.readline());r.update(rank=i,id=x['id'],length=len(terminal_modules(g,j)[0] if a.modules else suffix(g,j)))
            if a.modules:r.update(profile='modules')
            if a.diamond:r.update(profile='diamond')
            if a.long:r.update(long=True)
            print(pack(r),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('terminal producer failed')

def read_plan(R):
    return [dict(id=i,graph=g,first=j) for i,(g,j) in sorted(R.items()) if len(suffix(g,j))>=2]

def freeze(a):
    R=current();S=read_plan(R);M=read_modules(R);A=read_diamonds(R)
    seen=set();C=Counter();a.out.mkdir(exist_ok=True)
    records={};coverage=set()
    for path in a.raw:
        for l in path.open():
            r=json.loads(l);i=r['rank'];pr=r.get('profile','pure');plan={'pure':S,'modules':M,'diamond':A}[pr]
            need(type(i) is int and 0<=i<len(plan),'bad rank')
            v=(pr,bool(r.get('long')),i)
            need(v not in seen and r['id']==plan[i]['id'],'wrong search identity')
            seen.add(v);coverage.add(r['id']);C[r['status']]+=1
            if r['status']!='closed':continue
            if r['id'] not in records:records[r['id']]=r
    need({x['id'] for x in S}<=coverage,'incomplete terminal plan')
    from contextlib import ExitStack
    with ExitStack() as stack:
        dst=[stack.enter_context(lzma.open(a.out/f'pack-{k:02}.xz','wt',preset=3)) for k in range(8)]
        for k,r in enumerate(records.values()):dst[k%8].write(pack(r)+'\n')
    return dict(searched=len(coverage),tested_profiles=sum(C.values()),statuses=dict(C),candidates_unique=len(records))

def replay_pack(path,R):
    C=Counter();ids=set()
    with lzma.open(path,'rt') as f:
        for l in f:
            r=json.loads(l);i=r['id'];need(i in R and i not in ids and r['status']=='closed','bad proof scope')
            g,j=R[i];pr=r.get('profile','pure');mr=pr=='modules'
            D={'pure':model,'modules':module_model,'diamond':diamond_model}[pr](g,j)
            need(r['length']==len(terminal_modules(g,j)[0] if mr else suffix(g,j)),'wrong terminal run')
            import check_head
            check_head.HEAD_PREFIX_LIMIT=80 if r.get('long') else 16
            K=check(g,j,len(g),r['proof'],raw=D,threshold=512)
            need(sum(K.values())==r['nodes'],'wrong exact node count')
            ids.add(i);C.update(K)
    return ids,dict(C),digest(path.read_bytes())

def replay(a):
    R=current();seen=set();C=Counter();H=[]
    with ProcessPoolExecutor(max_workers=8) as p:
        for y in [p.submit(replay_pack,q,R) for q in a.packs]:
            I,N,h=y.result();need(not I&seen,'duplicate terminal proof')
            seen.update(I);C.update(N);H.append(h)
    return dict(schema='xilon.13.terminal-order.v1',initial=len(R),certified=len(seen),remaining=len(R)-len(seen),
                eligible=len(read_plan(R)),new_ids_sha256=id_digest(seen),remaining_ids_sha256=id_digest(R.keys()-seen),
                nodes=sum(C.values()),node_types=dict(C),archives=H)

def read_modules(R):
    return [dict(id=i,graph=g,first=j) for i,(g,j) in sorted(R.items())
            if len(terminal_modules(g,j)[0])>=2 and terminal_modules(g,j)[0][-1]==len(g)-1
            and terminal_modules(g,j)[1]]


def read_diamonds(R):
    return [dict(id=i,graph=g,first=j) for i,(g,j) in sorted(R.items())
            if len(suffix(g,j))>=2 and arms(g,j,suffix(g,j))]


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    q=sub.add_parser('plan');q.add_argument('--modules',action='store_true');q.add_argument('--diamond',action='store_true')
    q=sub.add_parser('produce');q.add_argument('plan',type=Path);q.add_argument('binary',type=Path)
    q.add_argument('--modules',action='store_true');q.add_argument('--diamond',action='store_true');q.add_argument('--long',action='store_true');q.add_argument('--ranks',type=Path);q.add_argument('--nodes',type=int,default=95000);q.add_argument('--shards',type=int,default=1);q.add_argument('--shard',type=int,default=0)
    q=sub.add_parser('freeze');q.add_argument('out',type=Path);q.add_argument('raw',nargs='+',type=Path)
    q=sub.add_parser('verify');q.add_argument('packs',nargs='+',type=Path)
    a=p.parse_args()
    if a.mode=='plan':
        for x in (read_diamonds(current()) if a.diamond else read_modules(current()) if a.modules else read_plan(current())):print(pack(x))
    elif a.mode=='produce':produce(a)
    else:print(json.dumps(freeze(a) if a.mode=='freeze' else replay(a),indent=2,sort_keys=True))
if __name__=='__main__':main()
