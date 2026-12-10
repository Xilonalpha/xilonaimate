"""Exact within-graph replay, with independent worker checks per inherited root."""
import argparse,json,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from round14 import ROOT,PREVIOUS,scope,mosaic
import phase_wave
from phase_wave import records
from ratio_screen import model_register
from relation_kernel import activate
from core_wave import models,check_head
from mosaic import need,digest,checksum

def offsets(tree,box):
    N=W=0;todo=[(*box,tree)]
    while todo:
        lo,hi,p=todo.pop();lo=list(lo);hi=list(hi)
        for upper,u,v,typ,t in p[0]:
            if typ==8:
                N+=1
                if upper and v>lo[u] or not upper and v>lo[u]+1:W+=1
            (hi if upper else lo)[u]=v
        op=p[1]
        if isinstance(op,list) and op[0]=='split':
            _,u,v,A,B=op
            l=lo[:];h=hi[:];l[u]=v+1;h[u]=v
            todo.extend(((lo,h,A),(l,hi,B)))
    return N,W

def replay_root(task):
    g,j,D,box,r,entries=task;activate();check_head.HEAD_PREFIX_LIMIT=80
    F={};V=phase_wave.check(g,j,len(g),r['proof'],raw=D,initial_box=box,threshold=512,frontier=F)
    need(sum(V.values())==r['nodes'],'wrong inherited node count')
    used=set();pending=len(F);N=W=C=J=0
    for path,tree in entries:
        k=tuple(path);need(k in F and k not in used,'path not at open leaf');used.add(k)
        G={};R=phase_wave.check(g,j,len(g),tree,raw=D,initial_box=F[k],threshold=512,frontier=G)
        pending+=len(G)-1;C+=not G;J+=sum(R.values())
        n,w=offsets(tree,F[k]);N+=n;W+=w
    return V,len(F),pending,N,W,C,J

def tags(z):
    count=Counter();stack=[(tree,False) for _,roots in z['grafts'] for _,tree in roots]
    while stack:
        p,nt=stack.pop();t=p[1];count['inner']+=nt
        name=t[0] if isinstance(t,list) else t
        if name=='split':stack.extend((q,nt) for q in t[3:5])
        elif name in ('rel-cover','rel-open'):
            count[name]+=1;stack.extend((q,True) for q in t[4] if q is not None)
            if name=='rel-open':count['arms']+=sum(q is not None for q in t[4])
        elif name in ('dyadic-barrier','phase-pair'):
            if nt:count['inner-'+name]+=1
            elif name=='dyadic-barrier':count[name]+=1
            else:count[('phase-pair',t[1])]+=1
    return count

def run(base,parent,delta):
    R=scope();S=dict(records(delta));need(S and S.keys()<=R,'wrong active scope')
    H=digest(base.read_bytes());T=digest(parent.read_bytes())
    need(H==phase_wave.BASE and T==phase_wave.PARENT,'wrong frozen archives')
    B=dict(records(base,S));A=dict(records(parent,S))
    need(B.keys()==A.keys()==S.keys(),'missing replay layer')
    activate();check_head.HEAD_PREFIX_LIMIT=80
    M=Counter();C=Counter();resolved=set();G={}
    for i,line in S.items():
        z=json.loads(line);b=json.loads(B[i]);o=json.loads(A[i])
        need(o['base_record']==digest(B[i].encode()) and z['parent_record']==digest(A[i].encode()),'wrong source link')
        g,j=model_register()[i];D=models(g,j);F={}
        V=phase_wave.check(g,j,len(g),b['proof'],raw=D,threshold=512,frontier=F)
        need(F and b['status']=='partial' and sum(V.values())==b['nodes']==o['base_nodes'],'invalid base frontier')
        targets={}
        for path,entries in z['grafts']:
            k=tuple(path);need(k not in targets and entries,'bad graft root');targets[k]=entries
        jobs=[];seen=set()
        for r in o['grafts']:
            k=tuple(r['path']);box=tuple(map(tuple,r['box']))
            need(k in F and F[k]==box and k not in seen,'broken inherited coverage');seen.add(k)
            jobs.append((g,j,D,box,r,targets.pop(k,())))
        need(not targets,'missing graft root')
        with ProcessPoolExecutor(max_workers=7) as ex:pieces=list(ex.map(replay_root,jobs))
        uncovered=len(F)-len(seen);counts=Counter()
        B0=P=uncovered;N=W=J=K=0
        for V,b0,p,n,w,c,j in pieces:
            counts.update(V);B0+=b0;P+=p;N+=n;W+=w;K+=c;J+=j
        need(dict(counts)==o['node_types'] and sum(counts.values())==o['nodes'] and B0==o['pending']
             and P==z['reported'],'wrong inherited totals')
        C.update(tags(z));M.update(dict(base_pending=B0,residual_pending=P,closed_subtrees=K,
                   delta_nodes=J,offset_events=N,multi_step_offset_events=W))
        if P==0:resolved.add(i)
    left=R-resolved
    return dict(M,schema='xilon.14.complementary-branches.v1',initial=len(R),attempted=len(S),certified=len(resolved),
        remaining=len(left),remaining_ids=sorted(left),remaining_ids_sha256=checksum(left),
        new_ids=sorted(resolved),new_ids_sha256=checksum(resolved),previous_receipt=PREVIOUS,
        base_archive=H,parent_archive=T,delta_archive=digest(delta.read_bytes()),
        historical_audit_remaining=0,omitted_inventory_separate=50772,
        phase_pair_leaves=[C[('phase-pair',x)] for x in range(4)],
        dyadic_barrier_leaves=C['dyadic-barrier'],relative_covers=C['rel-cover'],
        relative_inner_nodes=C['inner'],relative_phase_pair_leaves=C['inner-phase-pair'],
        relative_dyadic_barrier_leaves=C['inner-dyadic-barrier'],relative_partial_cells=C['rel-open'],
        relative_certified_arms=C['arms'])

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for k in ('base','parent','delta'):a.add_argument(k,type=Path)
    p=a.parse_args();print(json.dumps(run(p.base,p.parent,p.delta),indent=2,sort_keys=True))
