"""Resumable exact replay of open historical exponent cells."""
import argparse
from collections import Counter,defaultdict
from concurrent.futures import ProcessPoolExecutor
from contextlib import redirect_stdout
import io,json,lzma
from pathlib import Path
import subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_historical_offsets'))
from offset_wave import remainder,cells,refinements,need,digest,id_digest
import check_head
from check_head import check
from mass import head_line
from xilon_checkpoint_core import graft, flat_box

def scope():
    b=io.StringIO()
    with redirect_stdout(b):remainder()
    a=list(map(json.loads,b.getvalue().splitlines()))
    need(len(a)==18 and sum(len(r['open_cells']) for r in a)==34,'wrong frontier scope')
    return a

def jobs(S):
    out=[]
    for i,x in enumerate(S):
        g=tuple(map(tuple,x['graph']));j=x['first']
        for c in x['open_cells']:
            D=refinements(g,j,c)
            saved=x['open_subcells'].get(str(c))
            if D:
                out.extend((i,c,k,g,j,D[k]) for k in (range(3) if saved is None else saved))
            else:out.append((i,c,-1,g,j,cells(g,j)[c]))
    return out

def pack(c):
    return json.dumps(c,separators=(',',':'))

def generate(a):
    rows=[json.loads(line) for line in a.plan.open()]
    todo=jobs(rows)
    if a.target:
        todo=[j for j in todo if j[1]==1 and j[2]==2]
    cmd=[str(a.binary),str(a.nodes),'0','rise-frontier-long' if a.long_prefix else 'rise-frontier']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for i,c,k,g,j,D in todo[a.shard::a.shards]:
            base=head_line(g,j,len(g),D).rstrip()
            proc.stdin.write(base+' '+flat_box((0,)*len(g),(None,)*len(g))+'\n');proc.stdin.flush()
            r=json.loads(proc.stdout.readline())
            need(r['status'] in ('closed','partial'),'producer did not return a frontier')
            r.update(rank=i,cell=c,sub=k,id=rows[i]['id'])
            print(pack(r),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')

def load_raw(raw,S):
    J={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S)}
    seen=set()
    for p in raw:
        for line in p.open():
            r=json.loads(line);i,c,k=r['rank'],r['cell'],r['sub'];K=(i,c,k)
            need(K in J and K not in seen and r['id']==S[i]['id'],'wrong task identity')
            seen.add(K)
            yield K,r
    need(seen==J.keys(),'incomplete task plan')

def freeze(a):
    S=scope()
    a.out.mkdir(exist_ok=True)
    from contextlib import ExitStack
    stats=Counter(); replacements={}
    J={(i,c,k) for i,c,k,*_ in jobs(S)}
    for q in a.prefer:
        with q.open('rb') as f:
            while True:
                off=f.tell();line=f.readline()
                if not line:break
                r=json.loads(line);K=r['rank'],r['cell'],r['sub']
                need(K in J and K not in replacements and r['id']==S[K[0]]['id'],'unexpected targeted attempt')
                replacements[K]=(q,off,r['status'],r['nodes'])
    with ExitStack() as stack:
        dst=[stack.enter_context(lzma.open(a.out/f'pack-{k:02}.xz','wt',preset=3)) for k in range(8)]
        for (i,c,k),r in load_raw(a.raw,S):
            alt=replacements.get((i,c,k))
            if alt:
                q,off,st,nn=alt
                if (st=='closed' and (r['status']!='closed' or nn<r['nodes'])) or (st=='partial' and r['status']=='partial' and nn>r['nodes']):
                    with q.open('rb') as f:
                        f.seek(off);r=json.loads(f.readline())
            stats[r['status']]+=1
            dst[i%8].write(pack(r)+'\n')
    return dict(candidates=dict(stats),tasks=sum(stats.values()))

def proof_state(r,g,j,D):
    pending={}
    C=check(g,j,len(g),r['proof'],raw=D,threshold=512,frontier=pending)
    need(sum(C.values())==r['nodes'] and ((r['status']=='closed' and not pending)
         or (r['status']=='partial' and pending)),'invalid verified frontier')
    return C,pending

def replay_pack(path,S,J):
    found={};nodes=Counter();P=0
    with lzma.open(path,'rt') as f:
        for line in f:
            r=json.loads(line);i,c,k=r['rank'],r['cell'],r['sub'];K=(i,c,k)
            need(K in J and K not in found and r['id']==S[i]['id'],'wrong candidate scope')
            C,frontier=proof_state(r,*J[K])
            found[K]=not frontier;nodes.update(C);P+=len(frontier)
    return found,dict(nodes),P,digest(path.read_bytes())

def replay(paths):
    S=scope();J={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S)}
    got={};C=Counter();P=0;H=[]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for y in [ex.submit(replay_pack,p,S,J) for p in paths]:
            seen,nodes,p,h=y.result()
            need(not got.keys()&seen.keys(),'duplicate task artifact')
            got.update(seen);C.update(nodes);P+=p;H.append(h)
    return summarize(S,J,got,C,P,H)

def summarize(S,J,got,C,P,H):
    need(got.keys()==J.keys(),'incomplete proof archive coverage')
    parent=defaultdict(list)
    for (i,c,k),v in got.items():parent[i,c].append(v)
    closed={p for p,done in parent.items() if all(done)}
    full={x['id'] for i,x in enumerate(S) if all((i,c) in closed for c in x['open_cells'])}
    left={x['id'] for x in S}-full
    return dict(schema='xilon.18.frontier.v1',initial=18,certified=len(full),remaining=len(left),
                parent_cells_closed=len(closed),parent_cells_remaining=34-len(closed),tasks=len(got),
                tasks_complete=sum(got.values()),frontier_leaves=P,nodes=sum(C.values()),node_types=dict(C),
                new_ids_sha256=id_digest(full),remaining_ids_sha256=id_digest(left),archives=H)

def resume(a):
    S=scope();J={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S)}
    cmd=[str(a.binary),str(a.nodes),'0','rise-frontier-long' if a.long_prefix else 'rise-frontier']
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc,lzma.open(a.input,'rt') as f:
        for line in f:
            r=json.loads(line);i,c,k=r['rank'],r['cell'],r['sub'];K=(i,c,k)
            need(K in J and r['id']==S[i]['id'],'wrong resumed scope')
            g,j,D=J[K]
            C,F=proof_state(r,g,j,D)
            base=head_line(g,j,len(g),D).rstrip()
            for path,box in sorted(F.items(),key=lambda x:(len(x[0]),sum(x[1][0]),x[0]))[:a.boxes]:
                if sum(box[0])>1200:continue
                proc.stdin.write(base+' '+flat_box(*box)+'\n');proc.stdin.flush()
                sub=json.loads(proc.stdout.readline())
                need(sub['status'] in ('partial','closed'),'bad resumed candidate')
                r['proof']=graft(r['proof'],path,sub['proof'])
                r['nodes']+=sub['nodes']-1
            F={}
            C=check(g,j,len(g),r['proof'],raw=D,threshold=512,frontier=F)
            need(sum(C.values())==r['nodes'],'bad graft node count')
            r['status']='partial' if F else 'closed'
            print(pack(r),flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    sub.add_parser('plan')
    q=sub.add_parser('generate');q.add_argument('plan',type=Path);q.add_argument('binary',type=Path)
    q.add_argument('--long-prefix',action='store_true');q.add_argument('--target',action='store_true');q.add_argument('--nodes',type=int,default=54000);q.add_argument('--shards',type=int,default=1);q.add_argument('--shard',type=int,default=0)
    q=sub.add_parser('freeze');q.add_argument('out',type=Path);q.add_argument('raw',nargs='+',type=Path);q.add_argument('--prefer',nargs='+',type=Path,default=[])
    q=sub.add_parser('verify');q.add_argument('packs',nargs='+',type=Path);q.add_argument('--long-prefix',action='store_true')
    q=sub.add_parser('resume');q.add_argument('input',type=Path);q.add_argument('binary',type=Path)
    q.add_argument('--long-prefix',action='store_true');q.add_argument('--nodes',type=int,default=4000);q.add_argument('--boxes',type=int,default=8)
    a=p.parse_args()
    if getattr(a,'long_prefix',False):check_head.HEAD_PREFIX_LIMIT=80
    if a.mode=='plan':
        for x in scope():print(pack(x))
    elif a.mode=='generate':generate(a)
    elif a.mode=='resume':resume(a)
    else:print(json.dumps(freeze(a) if a.mode=='freeze' else replay(a.packs),indent=2,sort_keys=True))
if __name__=='__main__':main()
