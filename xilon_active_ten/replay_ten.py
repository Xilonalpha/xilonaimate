"""Replay only certificates from the frozen ten-case independent roster."""
import argparse,hashlib,json,lzma,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_complement'))
import round14,sharded,relation_kernel,phase_wave,core_wave,check_head
from corners import leaf as corner_leaf
from sparse_prefix import leaf as sparse_leaf
from motif import leaf as motif_leaf
from joint_guard import leaf as joint_leaf
from distinct_motif import leaf as distinct_leaf
from coupled_motif import leaf as coupled_leaf
from canonical_motif import leaf as canonical_leaf, reduce as canonical_reduce
from equal_joins import leaf as equal_join_leaf
from nonzero_motif import reduce as nonzero_reduce

PREVIOUS='651e74e15396633ba1b191814706123d35d97991ddca17634bd0631e6ef1f974'
def scope():
    raw=(ROOT/'xilon_active_complement'/'receipt.json').read_bytes()
    round14.mosaic.need(hashlib.sha256(raw).hexdigest()==PREVIOUS,'wrong frozen 10-case receipt')
    S=set(json.loads(raw)['remaining_ids'])
    round14.mosaic.need(len(S)==10 and S<=round14.scope(),'wrong 10-case scope')
    return S

def checked_order(graph,lo,tag):
    """Independently verify exponent row by expanding the pure factor."""
    if not isinstance(tag,list) or len(tag)!=4:return None
    _,k,b,_=tag;n=len(graph)
    if type(k) is not int or type(b) is not int or not 1<=k<n or not -1<=b<=n:return None
    p,q=graph[k-1]
    if tuple(graph[k])!=(p,p) or p!=k-1 or not 0<=q<p:return None
    z=d=1
    for v in range(q,p):
        if tuple(graph[v])!=(v,v):return None
        e=1<<min(lo[v],128);z*=e+1;d*=e
    if z>d<<(b+1):return None
    return tuple(int(i==k)-int(i==k-1) for i in range(n)),b

def replay_reduced(check,g,j,start,D,lo,hi,T,strong,tag,partial):
    if not isinstance(tag,list) or len(tag)!=2 or not isinstance(tag[1],list) or len(tag[1])>=4000:return False
    A=iter(tag[1]);open_=0
    def branch(L,H):
        nonlocal open_
        z=next(A,False)
        if z is False:return False
        if z is None:
            open_+=1;return partial
        check(g,j,start,z,raw=D,initial_box=(L,H),threshold=T,strong_final=strong)
        return True
    good=canonical_reduce(g,D,lo,hi,T,branch)
    return good and next(A,False) is False and (bool(open_)==partial)

def replay_nonzero(check,g,j,start,D,lo,hi,T,strong,tag):
    if not isinstance(tag,list) or len(tag)!=2 or not isinstance(tag[1],list) or len(tag[1])>55:return False
    A=iter(tag[1]);sentinel=object()
    def branch(L,H,rel):
        z=next(A,sentinel)
        if z is sentinel:return False
        check(g,j,start,z,raw=[*D,*rel],initial_box=(L,H),threshold=T,strong_final=strong)
        return True
    return nonzero_reduce(g,D,lo,hi,T,branch) and next(A,sentinel) is sentinel

def activate():
    orig=Path(check_head.__file__).read_bytes()
    if hashlib.sha256(orig).hexdigest()!='28c697b0232d58b3fb9521a7e0fbfba38427f7632d1f8f7798b1fda3dc0f6078':
        raise ValueError('wrong frozen checker')
    relation_kernel.original_activate()
    ns=phase_wave.check.__globals__
    body=orig.decode().split('\ndef check(',1)[1].split('\ndef audit(',1)[0]
    injected="""        elif tag=='phase-pair':
            good=phase_pair_leaf(graph,j,D,lo,hi,leaf)
        elif tag=='dyadic-barrier':
            good=barrier_leaf(graph,j,lo,leaf)
        elif tag=='pop-band':
            W=band_caps(graph,j,lo,hi);good=min(W)<=0 or W[-1]<=T
        elif tag=='rel-cover':
            good=relative_leaf(graph,j,start,D,lo,hi,leaf,T,strong_final,False)
        elif tag=='rel-open' and frontier is not None:
            good=relative_leaf(graph,j,start,D,lo,hi,leaf,T,strong_final,True)
            if good:frontier[path]=(tuple(lo),tuple(hi))
        elif tag=='phase':
"""
    marker="        elif tag=='phase':"
    more="""        elif tag=='corners':
            good=corner_leaf(graph,j,lo,hi,leaf)
        elif tag=='sparse-prefix':
            good=sparse_leaf(graph,j,lo,hi,leaf)
        elif tag=='joint-corners':
            good=joint_leaf(graph,j,lo,hi,leaf)
        elif tag in ('canonical-cover','canonical-open'):
            partial=tag=='canonical-open'
            good=(not partial or frontier is not None) and replay_reduced(check,graph,j,start,D,lo,hi,T,strong_final,leaf,partial)
            if good and partial:frontier[path]=(tuple(lo),tuple(hi))
        elif tag=='nonzero-cover':
            good=replay_nonzero(check,graph,j,start,D,lo,hi,T,strong_final,leaf)
        elif tag=='equal-join':
            good=equal_join_leaf(graph,D,lo,hi,T,leaf)
        elif tag=='canonical-motif':
            good=canonical_leaf(graph,D,lo,hi,T,leaf)
        elif tag=='distinct-coupled':
            good=coupled_leaf(graph,D,lo,hi,T,leaf)
        elif tag=='distinct-motif':
            good=distinct_leaf(graph,D,lo,hi,T,leaf)
        elif tag=='motif-collision':
            good=motif_leaf(graph,D,lo,hi,leaf,T)
        elif tag in ('chrono-order','chrono-open'):
            t=checked_order(graph,lo,leaf)
            good=t is not None
            if good and tag=='chrono-order':
                check(graph,j,start,leaf[3],raw=[*D,t],threshold=T,initial_box=(lo,hi),strong_final=strong_final)
            elif good:
                good=frontier is not None
                if good:
                    nested={}
                    check(graph,j,start,leaf[3],raw=[*D,t],threshold=T,initial_box=(lo,hi),strong_final=strong_final,frontier=nested)
                    good=bool(nested)
                    if good:frontier[path]=(tuple(lo),tuple(hi))
"""
    text='def check('+body.replace(marker,more+injected)
    ns.update(corner_leaf=corner_leaf,sparse_leaf=sparse_leaf,checked_order=checked_order,motif_leaf=motif_leaf,joint_leaf=joint_leaf,distinct_leaf=distinct_leaf,coupled_leaf=coupled_leaf,canonical_leaf=canonical_leaf,replay_reduced=replay_reduced,equal_join_leaf=equal_join_leaf,replay_nonzero=replay_nonzero)
    exec(compile(text,'<ten-case exact checker>','exec'),ns)
    phase_wave.check=core_wave.check=ns['check']

relation_kernel.original_activate=relation_kernel.activate

def run(base,parent,delta):
    sharded.activate=activate
    sharded.scope=scope
    sharded.PREVIOUS=PREVIOUS
    R=sharded.run(base,parent,delta)
    C=Counter()
    for _,line in sharded.records(delta):
        p=json.loads(line);stack=[t for _,r in p['grafts'] for _,t in r]
        while stack:
            t=stack.pop()[1]
            if not isinstance(t,list):continue
            if t[0]=='split':stack.extend(t[3:5])
            elif t[0] in ('rel-cover','rel-open'):stack.extend(p for p in t[4] if p is not None)
            elif t[0]=='nonzero-cover':
                C[t[0]]+=1;C['nonzero-checked-children']+=len(t[1]);stack.extend(t[1])
            elif t[0] in ('canonical-cover','canonical-open'):
                C[t[0]]+=1;C['canonical-checked-children']+=sum(q is not None for q in t[1])
                stack.extend(q for q in t[1] if q is not None)
            elif t[0] in ('chrono-order','chrono-open'):
                C[t[0]]+=1;stack.append(t[3])
            elif t[0] in ('corners','sparse-prefix','joint-corners','motif-collision','distinct-motif','distinct-coupled','canonical-motif','equal-join'):C[t[0]]+=1
    return dict(R,schema='xilon.10.chronology-corners.v1',new_rules=dict(C))

def pack(work,output,only_closed,selection=()):
    M=round14.mosaic;M.scope=scope
    with lzma.open(output,'wt',preset=6) as out:
        for i in sorted(scope()):
            h=hashlib.sha256(i.encode()).hexdigest()
            if selection and not any(h.startswith(x) for x in selection):continue
            p=ROOT/'xilon_active_phase'/'work'/(h+'.parent')
            base=p.read_bytes()
            V=[p.with_suffix('.'+x) for x in M.SUFFIXES]
            V.extend(p.with_suffix('.'+x) for x in ('sparse','corners'))
            V.extend(work.glob(h+'.*.chron'))
            V.extend(work/(h+'.'+x) for x in ('trial','target','dist','nonzero','unified'))
            R,N,C=M.fuse(base,(v.read_bytes() for v in V if v.is_file() and v.stat().st_size))
            if R['grafts'] and (not only_closed or not R['reported']):
                out.write(json.dumps(R,separators=(',',':'))+'\n')
                print(h,R['reported'],N,C,flush=True)

def motif_pack(work,output):
    from phase_wave import recover,digest
    def tally(root):
        open_=hit=0;stack=[root]
        while stack:
            t=stack.pop()[1]
            if t=='pending':open_+=1
            if isinstance(t,list):
                if t[0]=='split':stack.extend(t[3:5])
                elif t[0] in ('rel-open','chrono-open'):
                    open_+=1
                    if t[0]=='chrono-open':hit+=1
        return open_,hit
    with lzma.open(output,'wt',preset=6) as out:
        for i in sorted(scope()):
            h=hashlib.sha256(i.encode()).hexdigest()
            p=ROOT/'xilon_active_phase'/'work'/(h+'.parent')
            m=work/(h+'.motif')
            if not m.exists():continue
            base=p.read_bytes()
            R=recover(json.loads(base),json.loads(m.read_bytes()),digest(base))
            items=[];c=0;n=0
            for key,trees in R['grafts']:
                keep=[]
                for path,tree in trees:
                    x,k=tally(tree)
                    if k:
                        keep.append([path,tree]);n+=x-1;c+=k
                if keep:items.append([key,keep])
            if not items:continue
            R['grafts']=items;R['reported']=json.loads(base)['pending']+n
            out.write(json.dumps(R,separators=(',',':'))+'\n')
            print(h,c,R['reported'],flush=True)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    s=a.add_subparsers(dest='mode',required=True)
    v=s.add_parser('verify')
    for k in ('base','parent','delta'):v.add_argument(k,type=Path)
    p=s.add_parser('pack');p.add_argument('work',type=Path);p.add_argument('output',type=Path);p.add_argument('--only-closed',action='store_true');p.add_argument('--select',action='append',default=[])
    m=s.add_parser('motif-pack');m.add_argument('work',type=Path);m.add_argument('output',type=Path)
    q=a.parse_args()
    if q.mode=='verify':print(json.dumps(run(q.base,q.parent,q.delta),indent=2,sort_keys=True))
    elif q.mode=='motif-pack':motif_pack(q.work,q.output)
    else:pack(q.work,q.output,q.only_closed,q.select)
