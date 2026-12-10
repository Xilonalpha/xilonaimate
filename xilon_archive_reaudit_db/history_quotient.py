"""Re-certify previously unverified historical omissions by binomial quotients.

Archived status claims never supply proof premises or count as closures here.
The prior audit is matched by arithmetic and by its recorded ID digest.
"""
from argparse import ArgumentParser
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
from reconcile import digest,id_digest,need,read_sqlite,readjson

ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'xilon_exhaustivity_live'),str(ROOT/'xilon_sorted_rises')]
from audit import checked,scan
from binomial_quotient import checked_cap,fast_cap


def exact_record(db, certs):
    P=readjson(ROOT/'xilon_exhaustivity_live/history-receipt.json')
    db_sha=digest(db.read_bytes())
    raw=gzip.decompress(certs.read_bytes())
    need(db_sha==P['input_db_sha256'] and digest(raw)==P['input_history_unpacked_sha256'],
         'historical audit input digest mismatch')
    source=json.loads(raw)['records']
    D,n=read_sqlite(db)
    need(set(source)<=D.keys() and len(source)==P['original'],'unexpected historical universe')
    stage0=set(); stage1=set(); pending={}
    for ident,r in sorted(source.items()):
        g,c=ident.rsplit(':',1)
        graph=tuple(map(tuple,json.loads(g)))
        rises=(int(c)+1,len(graph))
        dom=any(p1>=p2 and q1>q2 for idx,(p2,q2) in enumerate(graph) for p1,q1 in graph[:idx])
        alt=all(max((q for p,q in graph[:idx] if p>=pp),default=-1)<=qq
                for idx,(pp,qq) in enumerate(graph))
        need(dom!=alt,'block order predicates differ')
        if dom or r['independent_certificate'] is not None:
            stage0.add(ident)
        else:
            c=checked(graph,rises,True)
            need(c==scan(graph,rises,True)[0],'old arithmetic predicates differ')
            if c in ('weight','phase'):stage1.add(ident)
            else:
                need(c=='open','unknown historical classification')
                pending[ident]=(graph,rises[0])
    need(len(stage0)==P['previously_verified'] and len(stage1)==P['newly_verified']
         and id_digest(stage1)==P['newly_verified_ids_sha256'] and len(pending)==P['remaining'],
         'prior historical status no longer matches pinned receipt')
    certified={}
    for i,(g,j) in pending.items():
        w=checked_cap(g,j)
        need(w==fast_cap(g,j),'forward and backward binomial profiles differ')
        if w<=512:certified[i]=w
    return {'schema':'xilon.historical-removal.binomial-quotient.v1',
            'scope':'historical removals exclusively; no active-register or omitted-head credit',
            'db_sha256':db_sha,
            'historical_audit_input_sha256':digest(raw),
            'prior_history_receipt_sha256':digest((ROOT/'xilon_exhaustivity_live/history-receipt.json').read_bytes()),
            'previously_unverified':len(pending),'new_independent_recertifications':len(certified),
            'remaining_historical_removals_to_recertify':len(pending)-len(certified),
            'new_ids_sha256':id_digest(certified),'cap_histogram':dict(Counter(certified.values())),
            'certified_upper_bounds':certified}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True)
    p.add_argument('--source',type=Path,default=ROOT/'xilon_history_audit/history.json.gz')
    a=p.parse_args()
    print(json.dumps(exact_record(a.db,a.source),indent=2,sort_keys=True))
