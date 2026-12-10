"""Append-only phase proof deltas checked against the pinned core archives."""
import argparse,json,lzma,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_core'))
from core_wave import checksum,scope,models,check,check_head,need,digest
PARENT='aa47671d1b3790921c5cfbe3cc2b45a7518683e847b34a6bd587403165efd062'
BASE='566a98f1783e2365e7fd7ae191a77cad01317b47d93bd2895065bbdf607ce19b'
OPEN='8624ae803cbd2b69bf32dd94b4a40cccd6ecc8eeb75e8046d716eea7eafbd177'

def diff(old,new,path=()):
    if old==new:return
    ol,op=old;nl,np=new
    if op=='pending':
        need(nl[:len(ol)]==ol,'modified prior propagation')
        yield [path,[nl[len(ol):],np]]
    else:
        need(isinstance(op,list) and op[0]=='split' and nl==ol and np[:3]==op[:3],
             'modified prior proof')
        for side in (0,1):yield from diff(op[3+side],np[3+side],path+(side,))

def recover(o,n,sha):
    need(o['id']==n['id'] and o['base_record']==n['base_record'],'new delta cites wrong case')
    M={tuple(r['path']):r for r in o['grafts']}
    N={tuple(r['path']):r for r in n['grafts']}
    need(M.keys()==N.keys() and len(N)==len(n['grafts']),'new delta changed inherited coverage')
    addons=[]
    for p,r in N.items():
        old=M[p]
        need(old['box']==r['box'],'changed root box')
        adds=list(diff(old['proof'],r['proof']))
        if adds:addons.append([p,adds])
    return dict(id=o['id'],parent_record=sha,grafts=addons,reported=n['pending'])

def records(path,only=None):
    seen=set()
    with lzma.open(path,'rt') as f:
        for l in f:
            i=json.loads(l)['id']
            if only is not None and i not in only:continue
            need(i not in seen,'duplicate case')
            seen.add(i);yield i,l

def verify_case(p0,p1,p2,graph,j):
    b,o,q=[p.read_text() for p in (p0,p1,p2)]
    z=json.loads(q);J=json.loads(o);i=z['id'];n=len(graph)
    B=json.loads(b);check_head.HEAD_PREFIX_LIMIT=80
    need(B['id']==J['id']==i and J['base_record']==digest(b.encode()),'wrong inherited base')
    need(z['parent_record']==digest(o.encode()),'wrong parent')
    D=models(graph,j);F0={};V=check(graph,j,n,B['proof'],raw=D,threshold=512,frontier=F0)
    need(F0 and B['status']=='partial' and sum(V.values())==B['nodes']==J['base_nodes'],'invalid base frontier')
    M={};C=Counter();old_n=len(F0)
    for r in J['grafts']:
        p=tuple(r['path']);box=tuple(map(tuple,r['box']))
        need(p in F0 and box==F0[p] and p not in M,'broken inherited coverage')
        F={};V=check(graph,j,n,r['proof'],raw=D,threshold=512,initial_box=box,frontier=F)
        need(sum(V.values())==r['nodes'],'bad inherited node count')
        M[p]=F;C.update(V);old_n+=len(F)-1
    need(old_n>0 and old_n==J['pending'] and J['status']=='partial'
         and sum(C.values())==J['nodes'] and dict(C)==J['node_types'],'wrong parent remainder')
    root_seen=set();node_count=0;closed=0;new_pending=old_n;cuts=Counter();wide=0
    for p,entries in z['grafts']:
        p=tuple(p)
        need(p in M and p not in root_seen and entries,'invalid graft root');root_seen.add(p)
        F=M[p]
        used=set()
        for k,sub in entries:
            k=tuple(k);need(k in F and k not in used,'path not at open leaf');used.add(k)
            Y={};V=check(graph,j,n,sub,raw=D,threshold=512,initial_box=F[k],frontier=Y)
            new_pending+=len(Y)-1;node_count+=sum(V.values());closed+=not Y
            stack=[(F[k][0],F[k][1],sub)]
            while stack:
                lo,hi,node=stack.pop()
                lo,hi=list(lo),list(hi)
                for high,u,v,typ,t in node[0]:
                    if typ==8:
                        cuts[(high,t)]+=1
                        if high and v>lo[u] or not high and v>lo[u]+1:wide+=1
                    (hi if high else lo)[u]=v
                op=node[1]
                if isinstance(op,list) and op[0]=='split':
                    _,u,v,L,R=op
                    upper=hi[:];upper[u]=v
                    lower=lo[:];lower[u]=v+1
                    stack.extend(((lo,upper,L),(lower,hi,R)))
    need(new_pending==z['reported'],'wrong inherited remainder')
    return i,old_n,new_pending,node_count,closed,sum(cuts.values()),wide

def verification(base,parent,delta):
    from tempfile import TemporaryDirectory
    need(digest(base.read_bytes())==BASE and digest(parent.read_bytes())==PARENT,'wrong frozen archives')
    R=set(json.loads((ROOT/'xilon_active_core/active-registry.json').read_text())['remaining_ids'])
    T=scope();need(len(R)==30 and checksum(R)==OPEN and R<=T.keys(),'wrong parent scope')
    with TemporaryDirectory() as td:
        tmp=Path(td)
        def extract(path,suffix,only=None):
            ans={}
            for i,l in records(path,only):
                d=tmp/(digest(i.encode())+suffix);d.write_text(l);ans[i]=d
            return ans
        S=extract(delta,'.delta');need(S and S.keys()<=R,'wrong delta scope')
        B=extract(base,'.base',S);P=extract(parent,'.parent',S)
        need(S.keys()==B.keys()==P.keys(),'missing layers')
        with ProcessPoolExecutor(max_workers=7) as ex:
            futures=[ex.submit(verify_case,B[i],P[i],S[i],*T[i]) for i in S]
            cases=sorted(f.result() for f in futures)
    good={i for i,_,p,*_ in cases if p==0}
    left=R-good
    result=dict(schema='xilon.30.joint-phase.v1',initial=len(R),attempted=len(cases),certified=len(good),
                remaining=len(left),remaining_ids=sorted(left),remaining_ids_sha256=checksum(left),
                new_ids_sha256=checksum(good),new_ids=sorted(good),delta_archive=digest(delta.read_bytes()),
                base_archive=BASE,parent_archive=PARENT,base_pending=sum(x[1] for x in cases),
                residual_pending=sum(x[2] for x in cases),delta_nodes=sum(x[3] for x in cases),
                closed_subtrees=sum(x[4] for x in cases),offset_events=sum(x[5] for x in cases),
                multi_step_offset_events=sum(x[6] for x in cases),historical_audit_remaining=0,
                omitted_inventory_separate=50772)
    return result

def packaging(work,delta):
    with lzma.open(delta,'wt',preset=6) as out:
        for p in sorted(work.glob('*.out')):
            z=p.with_suffix('.parent').read_bytes()
            a=recover(json.loads(z),json.loads(p.read_bytes()),digest(z))
            if a['grafts']:out.write(json.dumps(a,separators=(',',':'))+'\n')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);sub=cli.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('verify')
    for s in ('base','parent','delta'):a.add_argument(s,type=Path)
    a=sub.add_parser('pack')
    for s in ('work','delta'):a.add_argument(s,type=Path)
    a=cli.parse_args()
    if a.mode=='pack':packaging(a.work,a.delta)
    else:print(json.dumps(verification(a.base,a.parent,a.delta),indent=2,sort_keys=True))
