"""Reconcile complementary branches against the immutable 14-graph roster."""
import argparse,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_relational'))
import round17
from round17 import mosaic,records
PREVIOUS='6462257a299119f4f17abda8443a955f4ce1767070e83a610071868150a699ec'
mosaic.SUFFIXES=(*mosaic.SUFFIXES,'rfinish','rgrid','rswap','ladder','armmerge','resumearm')

def scope():
    raw=(ROOT/'xilon_active_relational'/'receipt.json').read_bytes()
    mosaic.need(mosaic.digest(raw)==PREVIOUS,'wrong 14-case receipt')
    j=json.loads(raw);S=set(j['remaining_ids'])
    mosaic.need(len(S)==14 and len(j['remaining_ids'])==14,'wrong 14-case scope')
    return S
def verification(base,parent,delta):
    R=scope();S={i for i,_ in records(delta)}
    mosaic.need(S and S<=R,'attempted graph not in 14-case scope')
    q=round17.verification(base,parent,delta);N=set(q['new_ids'])
    mosaic.need(N<=S,'unattempted new credit');L=R-N
    return dict(q,schema='xilon.14.complementary-branches.v1',initial=len(R),remaining=len(L),
                remaining_ids=sorted(L),remaining_ids_sha256=mosaic.checksum(L),previous_receipt=PREVIOUS)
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
    elif o.mode=='prepare':print(json.dumps(round17.round20.prepare(o.parent),separators=(',',':')))
    else:
        mosaic.scope=scope
        mosaic.pack(o.work,o.delta,o.select,o.only_closed)
