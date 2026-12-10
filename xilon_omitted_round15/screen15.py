"""Pass over the digest-pinned 17,361 remainder; separate exact replay."""
import argparse,hashlib,json,lzma,sys,subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from scope15 import ROOT,WORK,PRIOR,sha,inputs,key
sys.path.insert(0,str(ROOT/'xilon_active_ten'))
import replay_ten
from core_wave import head_line,models,flat_box
from cross_order import dominator,profile as crossed,independent as crossed_check
from family_heads import domain as colored_domain,mixed_checker
from binomial_quotient import checked_cap as check_binomial
from islands import core,shape
from copy_windows import projected,cyclic,phase_caps,fixedpoint
from copy_live import activate as activate_live
from backwards import backlinks
from grid_replay import activate_grid
from dbm_replay import activate_dbm
from ratio_replay import activate_ratio
from pure_order import canonical,edges,physical,physical_edges
from tri_order import canonical as canonical_tri,edges as tri_edges,zero_canonical
from hybrid_order import domain as hybrid_domain,blocks
from cross_modules import check_path
from cross_scalar import check_path as scalar_path
from reverse_order import reverse_domain
from linear_replay import activate_linear
from alternate import alternate
from crossing import cover
import phase_wave,check_head
def dmodel(g,j,profile,check=False):
    if profile=='combined-orders':return models(g,j)
    if profile in ('colored','ordered','relaxed'):return colored_domain(g,profile,j)
    if profile=='crossed-orders':
        D=models(g,j)
        return crossed_check(g,j,D).items() if check else crossed(g,j,D)
    if profile=='dominator-orders':return dominator(g,j,models(g,j),check)
    if profile=='reverse-order':return reverse_domain(g,j,check)
    if profile in ('tri-rising','tri-falling'):return alternate(g,j,check,profile)
    if profile=='hybrid-order':return hybrid_domain(g,j,check)
    if profile=='tri-zero':return zero_canonical(g,j,check)
    if profile=='tri-physical':return canonical_tri(g,j,check)
    if profile=='pure-order':return canonical(g,j,check)
    if profile=='pure-physical':return physical(g,j,check)
    if profile=='islands':return core(g,j,check)
    if profile=='copy-windows':return projected(g,j,check)
    if profile=='copy-cycles':return cyclic(g,j,check)
    if profile=='copy-phase':return phase_caps(g,j,check)
    if profile in ('copy-fixedpoint','copy-dynamic'):return fixedpoint(g,j,check)
    if profile=='copy-backwards':return backlinks(g,j,check)
    if profile in ('copy-strict','copy-grid','copy-dbm','copy-ratio'):return backlinks(g,j,check,True)
    return dominator(g,j,models(g,j),check)
def task(job):
    ix,ns,count,nodes,engine,limit,profile,exclude,offset,firsts=job
    known=set()
    for path in exclude:
        with lzma.open(path,'rt') as f:
            for l in f:
                r=json.loads(l);known.add((tuple(map(tuple,r['head'])),r['first']))
    Q=[]
    for l in (WORK/'open.jsonl').open():
        g,j,m=json.loads(l)
        if len(g) not in ns or firsts is not None and j not in firsts:continue
        g=tuple(map(tuple,g))
        if (g,j) in known or (profile=='islands' and not shape(g,j)[0]) or (profile in ('tri-physical','tri-zero') and not tri_edges(g,j)) or (profile in ('hybrid-order','tri-rising','tri-falling') and not all(blocks(g,j))) or (profile=='reverse-order' and not any(blocks(g,j))) or (profile=='pure-order' and not edges(g,j)) or (profile=='pure-physical' and not physical_edges(g,j)):continue
        Q.append((g,j,m))
    Q.sort(key=lambda t:(-t[2],len(t[0]),t[1],t[0]));Q=Q[offset:offset+limit]
    binary=ROOT/'xilon_active_balanced'/'work'/engine
    O=WORK/f'{profile}-{nodes}-{ix:02}.xz';C=Counter()
    with lzma.open(O,'wt',preset=3) as f, subprocess.Popen([str(binary),str(nodes),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        for i in range(ix,len(Q),count):
            g,j,k=Q[i];n=len(g);D=dmodel(g,j,profile)
            p.stdin.write(head_line(g,j,n,D).rstrip()+' '+flat_box((0,)*n,(None,)*n)+'\n');p.stdin.flush()
            x=json.loads(p.stdout.readline());C[x['status']]+=1
            if x['status']!='closed':continue
            f.write(json.dumps(dict(head=g,first=j,multiplicity=k,status='closed',profile=profile,proof=x['proof'],nodes=x['nodes']),separators=(',',':'))+'\n')
        p.stdin.close()
        if p.wait():raise ValueError('bad family producer exit')
    print(ix,dict(C),flush=True)
def verify_head(q,g,j,live=False,allow_rise=True):
    n=len(g)
    if q['status']!='closed' or type(q['nodes']) is not int or q['nodes']<1 or key(q)!=(g,j):
        raise ValueError('bad proof header')
    if q['profile']=='rise-cover':
        if not allow_rise:raise ValueError('nested rise cover')
        t,J=cover(g,j,q['witness'],True)
        children=q['children']
        if len(children)!=len(J) or q['proof']!=[[],'rise-cover']:raise ValueError('incomplete relocated-rise cover')
        nodes=0
        for child,k in zip(children,J,strict=True):
            z,live=verify_head(child,t,k,live,False);nodes+=z
        if nodes!=q['nodes']:raise ValueError('wrong cover size')
        return nodes,live
    label=q['profile']
    if label in ('cross-module','cross-scalar','cross-quotient'):
        path=q['exchange']
        if (not path and q['profile']!='cross-quotient') or len(path)>2048:raise ValueError('bad module witness')
        if label=='cross-module':
            if any(type(k) is not int for k in path):raise ValueError('bad cross-module witness')
            g=check_path(g,j,path)
        else:g=scalar_path(g,j,path)
        if g!=tuple(map(tuple,q['source_head'])):raise ValueError('wrong transplanted head')
        label=q['source_profile']
        if q['profile']=='cross-quotient':
            if label not in ('binomial','mixed_quotient','mantissa_quotient'):
                raise ValueError('bad source quotient')
            fun=check_binomial if label=='binomial' else mixed_checker(label)
            w=fun(g,j)
            if type(w) is not int or w!=q['source_cap'] or not 0<=w<=1<<(n-2) or q['nodes']!=1:
                raise ValueError('transplanted quotient bound failed')
            return 1,live
    if q.get('linear') is True:
        if live!='linear':activate_linear();live='linear'
    else:
        if live=='linear':replay_ten.activate();live=False
        if label=='copy-ratio' and live!='ratio':activate_ratio();live='ratio'
        if label=='copy-dbm' and live!='dbm':activate_dbm();live='dbm'
        if label in ('copy-grid','pure-physical','tri-physical','tri-zero','hybrid-order','reverse-order','tri-rising','tri-falling') and live!='grid':activate_grid();live='grid'
        if label in ('copy-dynamic','copy-backwards','copy-strict') and live!='copy':activate_live();live='copy'
        if label not in ('copy-grid','pure-physical','tri-physical','tri-zero','hybrid-order','reverse-order','tri-rising','tri-falling','copy-dbm','copy-ratio','copy-dynamic','copy-backwards','copy-strict') and live:replay_ten.activate();live=False
    if label not in ('combined-orders','crossed-orders','dominator-orders','colored','ordered','relaxed','islands','mixed-dag','copy-windows','copy-cycles','copy-phase','copy-fixedpoint','copy-dynamic','copy-backwards','copy-strict','copy-grid','copy-dbm','copy-ratio','pure-order','pure-physical','tri-physical','tri-zero','hybrid-order','reverse-order','tri-rising','tri-falling'):raise ValueError('bad profile')
    D=dmodel(g,j,label)
    if dict(D)!=dict(dmodel(g,j,label,True)):raise ValueError('independent exact domain disagrees')
    V=phase_wave.check(g,j,n,q['proof'],raw=D,threshold=1<<(n-2))
    if sum(V.values())!=q['nodes']:raise ValueError('wrong outer proof size')
    return q['nodes'],live

def replay(path,I,K):
    replay_ten.activate();check_head.HEAD_PREFIX_LIMIT=80;live=False
    S=set();G={}
    with lzma.open(path,'rt') as f:
        for l in f:
            q=json.loads(l);g=tuple(map(tuple,q['head']));j=q['first'];key=(g,j);n=len(g)
            if (q['status']!='closed' or type(q['multiplicity']) is not int or
                    key not in I or key in K or key in S or I[key]!=q['multiplicity']):raise ValueError('invalid omitted scope')
            _,live=verify_head(q,g,j,live)
            S.add(key);G[key]=l
    return G
def check(paths,dest):
    I,d,K,P=inputs();Q={}
    with ProcessPoolExecutor(max_workers=min(8,len(paths))) as ex:
        for z in [ex.submit(replay,p,I,K) for p in paths]:
            for k,v in z.result().items():Q.setdefault(k,v)
    R=I.keys()-(K|Q.keys())
    X=Counter();L=Counter();Z=Counter()
    for k,l in Q.items():
        X[len(k[0])]+=I[k];Z[json.loads(l)['profile']]+=I[k]
    for k in R:L[len(k[0])]+=I[k]
    with lzma.open(dest,'wt',preset=4) as f:
        for k,l in sorted(Q.items()):f.write(l)
    return dict(schema='xilon.omitted.round15.exact.v1',manifest_sha256=d,prior_receipt_sha256=sha(PRIOR.read_bytes()),
                archive_sha256=sha(dest.read_bytes()),prior_open=P['remaining'],verified_new_heads=len(Q),
                verified_new_configurations=sum(X.values()),remaining=sum(L.values()),verified_cases_by_head_length=dict(X),
                remaining_cases_by_head_length=dict(L),credited_configurations_by_profile=dict(Z),
                verified_outer_nodes=sum(json.loads(l)['nodes'] for l in Q.values()))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);s=a.add_subparsers(dest='mode',required=True)
    p=s.add_parser('produce');p.add_argument('--nodes',type=int,default=300)
    p.add_argument('--lengths',type=int,nargs='+',default=[8,9,10,11])
    p.add_argument('--workers',type=int,default=8);p.add_argument('--engine',default='pair')
    p.add_argument('--limit',type=int,default=999999)
    p.add_argument('--offset',type=int,default=0)
    p.add_argument('--firsts',type=int,nargs='+')
    p.add_argument('--exclude',type=Path,nargs='*',default=[])
    p.add_argument('--profile',choices=('islands','mixed-dag','copy-windows','copy-cycles','copy-phase','copy-fixedpoint','copy-dynamic','copy-backwards','copy-strict','copy-grid','copy-dbm','copy-ratio','pure-order','pure-physical','tri-physical','tri-zero','hybrid-order','reverse-order','tri-rising','tri-falling'),default='mixed-dag')
    r=s.add_parser('verify');r.add_argument('output',type=Path);r.add_argument('paths',nargs='+',type=Path)
    o=a.parse_args()
    if o.mode=='produce':
        with ProcessPoolExecutor(max_workers=o.workers) as e:
            list(e.map(task,[(ix,o.lengths,o.workers,o.nodes,o.engine,o.limit,o.profile,o.exclude,o.offset,o.firsts) for ix in range(o.workers)]))
    else:print(json.dumps(check(o.paths,o.output),indent=2,sort_keys=True))
