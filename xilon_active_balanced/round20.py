"""Reconcile bounded search and dyadic barriers with the 20-case register."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_mosaic'))
import mosaic
import ratio_kernel
import barrier_kernel
from phase_wave import records
PREVIOUS='39c2cfda50299fa16e6802a53639a6d162a1e0c7c6e07495d02414113d5c4fa4'
mosaic.SUFFIXES=(*mosaic.SUFFIXES,'balance','barrier','seal','last','paircut')

def scope():
    raw=(ROOT/'xilon_active_mosaic'/'receipt.json').read_bytes()
    mosaic.need(mosaic.digest(raw)==PREVIOUS,'wrong 20-case receipt')
    j=json.loads(raw);S=set(j['remaining_ids'])
    mosaic.need(len(S)==20 and len(j['remaining_ids'])==20,'wrong 20-case scope')
    return S

def verification(base,parent,delta):
    R=scope();S={i for i,_ in records(delta)}
    mosaic.need(S and S<=R,'attempted graph not in 20-case scope')
    old=ratio_kernel.activate
    try:
        ratio_kernel.activate=barrier_kernel.activate
        q=mosaic.verification(base,parent,delta)
    finally:
        ratio_kernel.activate=old
    N=set(q['new_ids']);mosaic.need(N<=S,'unattempted new credit')
    L=R-N;tags=0
    for _,line in records(delta):
        for _, grafts in json.loads(line)['grafts']:
            for _,p in grafts:
                todo=[p]
                while todo:
                    t=todo.pop()[1]
                    if isinstance(t,list) and t[0]=='split':todo.extend(t[3:5])
                    elif isinstance(t,list) and t[0]=='dyadic-barrier':tags+=1
    return dict(q,schema='xilon.20.balanced-frontier.v1',initial=len(R),remaining=len(L),
                remaining_ids=sorted(L),remaining_ids_sha256=mosaic.checksum(L),
                previous_receipt=PREVIOUS,dyadic_barrier_leaves=tags)

def prepare(f):
    from xilon_checkpoint_core import graft
    s=f.read_bytes();p=json.loads(s)
    options=[f.with_suffix('.'+x) for x in mosaic.SUFFIXES]
    E,_,_=mosaic.fuse(s,(q.read_bytes() for q in options if q.exists()))
    R={tuple(r['path']):r for r in p['grafts']}
    for path,items in E['grafts']:
        r=R[tuple(path)]
        for cell,sub in items:graft(r['proof'],cell,sub)
    p['pending']=E['reported'];return p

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
    elif o.mode=='prepare':print(json.dumps(prepare(o.parent),separators=(',',':')))
    else:
        mosaic.scope=scope
        mosaic.pack(o.work,o.delta,o.select,o.only_closed)
