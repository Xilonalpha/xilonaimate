"""Replay changed paths only. Never issues complete-graph credit."""
import argparse,json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import replay_ten as k
from sharded import digest,records,need

def checked(q):
    i,b,o,z=q
    need(digest(b.encode())==json.loads(o)['base_record'] and digest(o.encode())==json.loads(z)['parent_record'],'missing immutable provenance')
    b,o,z=map(json.loads,(b,o,z))
    k.activate();k.check_head.HEAD_PREFIX_LIMIT=80
    from ratio_screen import model_register
    g,j=model_register()[i];D=k.core_wave.models(g,j);n=len(g)
    F={};V=k.phase_wave.check(g,j,n,b['proof'],raw=D,threshold=512,frontier=F)
    need(F and b['status']=='partial' and sum(V.values())==b['nodes']==o['base_nodes'],'bad original frontier')
    A={tuple(r['path']):r for r in o['grafts']}
    used=set();count=Counter();new_pending=o['pending']
    for path,children in z['grafts']:
        root=tuple(path)
        need(root in A and root not in used and root in F and children,'bad root')
        used.add(root);h=A[root]
        need(F[root]==tuple(map(tuple,h['box'])),'wrong inherited box')
        L={};C=k.phase_wave.check(g,j,n,h['proof'],raw=D,initial_box=F[root],threshold=512,frontier=L)
        need(sum(C.values())==h['nodes'],'wrong inherited node count')
        paths=set()
        for p,tree in children:
            p=tuple(p)
            need(p in L and p not in paths,'bad open target');paths.add(p)
            M={};B=k.phase_wave.check(g,j,n,tree,raw=D,initial_box=L[p],threshold=512,frontier=M)
            count.update(B);new_pending+=len(M)-1
    need(new_pending==z['reported'] and new_pending>0,'wrong partial remainder')
    return i,count

def run(base,parent,delta):
    H=digest(base.read_bytes());T=digest(parent.read_bytes())
    need(H==k.phase_wave.BASE and T==k.phase_wave.PARENT,'wrong frozen layers')
    S=dict(records(delta));need(S and S.keys()<=k.scope(),'wrong ten-case scope')
    B=dict(records(base,S));A=dict(records(parent,S))
    need(B.keys()==A.keys()==S.keys(),'incomplete provenance')
    D={}
    with ProcessPoolExecutor(max_workers=7) as e:
        for i,C in e.map(checked,[(i,B[i],A[i],S[i]) for i in S]):D[i]=dict(C)
    N=Counter()
    for c in D.values():N.update(c)
    return dict(schema='xilon.10.partial-proof-only.v1',attempted=len(D),active_remaining=len(k.scope()),graphs_certified=0,
                historical_audit_remaining=0,omitted_inventory_separate=50772,
                verified_nested_roots=N['chrono-open'],verified_nodes=sum(N.values()),node_types=dict(N),
                graph_nodes=D,certificate_sha256=digest(delta.read_bytes()),prior_roster_sha256=k.PREVIOUS,
                base_archive=H,parent_archive=T)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    for p in ('base','parent','delta'):a.add_argument(p,type=Path)
    p=a.parse_args();print(json.dumps(run(p.base,p.parent,p.delta),indent=2,sort_keys=True))
