"""Append-only proof extensions for the verified 17-graph register."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_balanced'))
import round20
from round20 import mosaic,records
PREVIOUS='a6ab174d24def4a1bac26ad764efb821ac8e11339afbec1bbe9e262cb03c3a6d'
mosaic.SUFFIXES=(*mosaic.SUFFIXES,'rel','rdepth','geom2','collision')
def scope():
    b=(ROOT/'xilon_active_balanced'/'receipt.json').read_bytes()
    mosaic.need(mosaic.digest(b)==PREVIOUS,'wrong 17-case receipt')
    r=json.loads(b);S=set(r['remaining_ids'])
    mosaic.need(len(S)==17 and len(r['remaining_ids'])==17,'wrong 17-case scope')
    return S
def verification(base,parent,delta):
    R=scope();S={i for i,_ in records(delta)}
    mosaic.need(S and S<=R,'attempted graph not in 17-case scope')
    import relation_kernel
    from round20 import barrier_kernel
    old=barrier_kernel.activate
    try:
        barrier_kernel.activate=relation_kernel.activate
        q=round20.verification(base,parent,delta)
    finally:
        barrier_kernel.activate=old
    N=set(q['new_ids']);mosaic.need(N<=S,'unattempted new credit')
    L=R-N;tags=inner=0;paired=0;barriers=0;partial=arms=0
    for _,line in records(delta):
        for _, grafts in json.loads(line)['grafts']:
            for _,p in grafts:
                todo=[(p,False)]
                while todo:
                    p,nested=todo.pop();t=p[1];inner+=nested
                    if isinstance(t,list) and t[0]=='split':todo.extend((z,nested) for z in t[3:5])
                    elif isinstance(t,list) and t[0]=='rel-cover':
                        tags+=1;todo.extend((z,True) for z in t[4])
                    elif isinstance(t,list) and t[0]=='rel-open':
                        partial+=1;arms+=sum(z is not None for z in t[4])
                        todo.extend((z,True) for z in t[4] if z is not None)
                    elif nested and isinstance(t,list) and t[0]=='phase-pair':paired+=1
                    elif nested and isinstance(t,list) and t[0]=='dyadic-barrier':barriers+=1
    return dict(q,schema='xilon.17.relational-cover.v1',initial=len(R),remaining=len(L),
                remaining_ids=sorted(L),remaining_ids_sha256=mosaic.checksum(L),
                previous_receipt=PREVIOUS,relative_covers=tags,relative_inner_nodes=inner,
                relative_phase_pair_leaves=paired,relative_dyadic_barrier_leaves=barriers,relative_partial_cells=partial,relative_certified_arms=arms)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='mode',required=True)
    b=sub.add_parser('verify')
    for s in ('base','parent','delta'):b.add_argument(s,type=Path)
    b=sub.add_parser('pack')
    for s in ('work','delta'):b.add_argument(s,type=Path)
    b.add_argument('--select',action='append',default=[])
    b.add_argument('--only-closed',action='store_true')
    b=sub.add_parser('prepare');b.add_argument('parent',type=Path)
    o=a.parse_args()
    if o.mode=='verify':print(json.dumps(verification(o.base,o.parent,o.delta),indent=2,sort_keys=True))
    elif o.mode=='prepare':print(json.dumps(round20.prepare(o.parent),separators=(',',':')))
    else:
        mosaic.scope=scope
        mosaic.pack(o.work,o.delta,o.select,o.only_closed)
