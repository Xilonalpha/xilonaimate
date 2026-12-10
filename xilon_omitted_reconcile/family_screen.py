"""Ordered family certificates for the exact omitted remainder."""
import argparse,hashlib,json,lzma,sys,subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scope import ROOT,WORK,PRIOR,sha,setup,PIN
sys.path.insert(0,str(ROOT/'xilon_active_ten'))
import replay_ten
from core_wave import head_line,models,flat_box
from motif import geometry
import phase_wave,check_head
from family_heads import domain
from cross_order import profile as cross,independent as cross_check,dominator

def data():
    A=[]
    for l in (WORK/'open.jsonl').open():
        g,j,m=json.loads(l);A.append((tuple(map(tuple,g)),j,m))
    return sorted(A,key=lambda x:(len(x[0]),-x[2],not geometry(x[0]),x[1],x[0]))

def produce(job):
    ix,ns,count,nodes,engine,limit,profile=job
    Q=[r for r in data() if len(r[0]) in ns][:limit]
    binary=ROOT/'xilon_active_balanced'/'work'/engine
    O=WORK/f'{profile}-{nodes}-{ix:02}.xz';C=Counter()
    with lzma.open(O,'wt',preset=3) as f, subprocess.Popen([str(binary),str(nodes),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        for i in range(ix,len(Q),count):
            g,j,k=Q[i];n=len(g);D=models(g,j) if profile!='colored' else domain(g,'colored',j)
            if profile=='crossed-orders':D=cross(g,j,D)
            elif profile=='dominator-orders':D=dominator(g,j,D)
            p.stdin.write(head_line(g,j,n,D).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            x=json.loads(p.stdout.readline());C[x['status']]+=1
            if x['status']!='closed':continue
            f.write(json.dumps(dict(head=g,first=j,multiplicity=k,status='closed',profile=profile,proof=x['proof'],nodes=x['nodes']),separators=(',',':'))+'\n')
        p.stdin.close()
        if p.wait():raise ValueError('bad family producer exit')
    print(ix,dict(C),flush=True)

def replay(path,I,K):
    replay_ten.activate();check_head.HEAD_PREFIX_LIMIT=80
    S=set();C=Counter();M={}
    with lzma.open(path,'rt') as f:
        for l in f:
            q=json.loads(l);g=tuple(map(tuple,q['head']));j=q['first'];key=(g,j)
            if (q['status']!='closed' or type(q['multiplicity']) is not int or
                    key not in I or key in K or key in S or I[key]!=q['multiplicity']):raise ValueError('invalid omitted scope')
            n=len(g);label=q['profile']
            if label=='combined-orders':D=models(g,j)
            elif label=='crossed-orders':
                source=models(g,j);D=cross(g,j,source)
                if dict(D)!=cross_check(g,j,source):raise ValueError('independent crossed geometry disagrees')
            elif label=='dominator-orders':
                source=models(g,j);D=dominator(g,j,source)
                if dict(D)!=dict(dominator(g,j,source,True)):raise ValueError('independent dominator row disagrees')
            elif label=='colored':D=domain(g,'colored',j)
            else:raise ValueError('unexpected geometry')
            V=phase_wave.check(g,j,n,q['proof'],raw=D,threshold=1<<(n-2))
            if sum(V.values())!=q['nodes']:raise ValueError('wrong outer proof size')
            S.add(key);C.update(V);M[key]=l
    return S,C,M

def verify(paths,dest):
    I,d,K,P,H=setup();S=set();C=Counter();Q={}
    with ProcessPoolExecutor(max_workers=min(8,len(paths))) as ex:
        for task in [ex.submit(replay,p,I,K) for p in paths]:
            s,c,q=task.result()
            # Different portfolios may solve the same head. Replay both but
            # credit its exact continuation set once; choose the first proof.
            S|=s;C.update(c)
            for k,v in q.items():Q.setdefault(k,v)
    R=I.keys()-(K|S);u=sum(I[k] for k in S)
    counts=Counter();remain=Counter()
    for g,j in S:counts[len(g)]+=I[g,j]
    for g,j in R:remain[len(g)]+=I[g,j]
    with lzma.open(dest,'wt',preset=4) as f:
        for k,l in sorted(Q.items()):f.write(l)
    return dict(schema='xilon.omitted.structural-reconcile.v1',manifest_sha256=d,previous_receipt_sha256=sha(PRIOR.read_bytes()),
                archive_sha256=sha(dest.read_bytes()),prior_open=P['remaining'],verified_new_heads=len(S),
                verified_new_configurations=u,remaining=sum(remain.values()),verified_cases_by_head_length=dict(counts),
                remaining_cases_by_head_length=dict(remain),remaining_heads=len(R),
                verified_outer_nodes_all_portfolios=sum(C.values()),node_types=dict(C))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest='mode',required=True)
    p=s.add_parser('produce');p.add_argument('--nodes',type=int,default=300)
    p.add_argument('--lengths',type=int,nargs='+',default=[8,9,10,11])
    p.add_argument('--workers',type=int,default=8);p.add_argument('--engine',default='pair')
    p.add_argument('--limit',type=int,default=999999)
    p.add_argument('--profile',choices=('combined-orders','colored','crossed-orders','dominator-orders'),default='combined-orders')
    r=s.add_parser('verify');r.add_argument('output',type=Path);r.add_argument('paths',nargs='+',type=Path)
    o=a.parse_args()
    if o.mode=='produce':
        with ProcessPoolExecutor(max_workers=o.workers) as e:
            list(e.map(produce,[(ix,o.lengths,o.workers,o.nodes,o.engine,o.limit,o.profile) for ix in range(o.workers)]))
    else:print(json.dumps(verify(o.paths,o.output),indent=2,sort_keys=True))
