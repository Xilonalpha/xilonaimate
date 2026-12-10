"""Verify graph-complete selective bundles with independent inherited-box replay."""
import argparse,json,lzma
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from frontier_wave import scope,jobs,proof_state,digest,need,id_digest
from check_head import check
import check_head

def verify_graft(g,j,D,base_line,base,F,r):
    K=(base['rank'],base['cell'],base['sub'])
    need(tuple(r['key'])==K and r['id']==base['id'] and
         r['base_record']==digest(base_line.encode()),'wrong source record for graft')
    seen=set();F2={};nodes=0
    check_head.HEAD_PREFIX_LIMIT=80
    for p in r['patches']:
        path=tuple(p['path']);box=tuple(map(tuple,p['box']))
        need(path in F and box==F[path] and path not in seen,'wrong certified box')
        FF={};C=check(g,j,len(g),p['proof'],raw=D,threshold=512,frontier=FF,initial_box=box)
        need(sum(C.values())==p['nodes'],'wrong delta nodes')
        nodes+=sum(C.values());seen.add(path);F2.update({path+k:v for k,v in FF.items()})
    F2.update({k:v for k,v in F.items() if k not in seen})
    need(len(seen)==r['checked_patches'] and len(F2)==r['pending']
         and r['status']==('partial' if F2 else 'closed'),'wrong delta status')
    return F2,nodes,len(seen)

def one(payload):
    K,id,g,j,D,line,r=payload
    base=json.loads(line)
    need(K==(base['rank'],base['cell'],base['sub']) and id==base['id'],'bad root tile identity')
    check_head.HEAD_PREFIX_LIMIT=16
    C,F=proof_state(base,g,j,D)
    delta=0;patches=0
    if r is not None:F,delta,patches=verify_graft(g,j,D,line,base,F,r)
    need(not F,'bundle contains incomplete graph')
    return K,sum(C.values()),delta,patches

def verify(basepath,deltapath):
    S=scope()
    prior={r['id'] for r in S if len(r['open_cells'])==1}
    K={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S)}
    delta={}
    with lzma.open(deltapath,'rt') as f:
        for l in f:
            r=json.loads(l);key=tuple(r['key'])
            need(key not in delta,'duplicate delta')
            delta[key]=r
    todo=[];seen=set()
    with lzma.open(basepath,'rt') as f:
        for l in f:
            r=json.loads(l);i,c,k=r['rank'],r['cell'],r['sub'];t=(i,c,k)
            need(t in K and t not in seen and S[i]['id'] not in prior,'incorrect priority bundle scope')
            todo.append((t,S[i]['id'],*K[t],l,delta.pop(t,None)));seen.add(t)
    ranks={k[0] for k in seen}
    need(not delta and seen and seen=={j for j in K if j[0] in ranks},'missing or unused tile')
    with ProcessPoolExecutor(max_workers=8) as ex:out=list(ex.map(one,todo))
    ids={S[i]['id'] for i in ranks};R={x['id'] for x in S}-prior-ids
    return dict(schema='xilon.16.frontier-extension.v1',initial=len(S)-len(prior),certified=len(ids),
        remaining=len(R),new_ids_sha256=id_digest(ids),remaining_ids_sha256=id_digest(R),
        base_archive=digest(basepath.read_bytes()),delta_archive=digest(deltapath.read_bytes()),
        base_nodes=sum(x[1] for x in out),delta_nodes=sum(x[2] for x in out),whole_tiles=len(out),
        patched_leaves=sum(x[3] for x in out))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('delta',type=Path)
    a=p.parse_args();print(json.dumps(verify(a.base,a.delta),indent=2,sort_keys=True))
