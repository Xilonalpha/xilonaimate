"""Apply the independent mixed quotient to the still-unverified historical IDs."""
from argparse import ArgumentParser
from collections import Counter
import gzip
import json
from pathlib import Path
import sys
from history_quotient import ROOT, exact_record
from reconcile import digest,id_digest,need,readjson
from audit import checked
sys.path.insert(0,str(ROOT/'xilon_archive_reaudit_methods'))
from mixed_quotient import cap,checked_cap


def exact_mixed(db,source):
    pure_path=Path(__file__).with_name('history-quotient-receipt.json')
    old=readjson(pure_path)
    need(old==json.loads(json.dumps(exact_record(db,source))), 'pure history receipt fails replay')
    H=json.loads(gzip.decompress(source.read_bytes()))['records']
    pure=old['certified_upper_bounds']
    pending=set();certified={}
    for i,r in sorted(H.items()):
        g,c=i.rsplit(':',1)
        graph=tuple(map(tuple,json.loads(g)))
        first=int(c)+1
        dom=any(p1>=p2 and q1>q2 for idx,(p2,q2) in enumerate(graph) for p1,q1 in graph[:idx])
        if i in pure or dom or r['independent_certificate'] is not None or checked(graph,(first,len(graph)),True)!='open':
            continue
        pending.add(i)
        w=checked_cap(graph,first)
        need(w==cap(graph,first),'mixed quotient producer and replay disagree')
        if w<=512:certified[i]=w
    need(len(pending)==old['remaining_historical_removals_to_recertify'],
         'mixed quotient applied to an unexpected scope')
    return {'schema':'xilon.historical-removal.mixed-quotient.v1',
            'scope':'historical removals exclusively; no active-register or omitted-head credit',
            'db_sha256':old['db_sha256'],
            'pure_history_receipt_sha256':digest(pure_path.read_bytes()),
            'previously_unverified':len(pending),'incoming_ids_sha256':id_digest(pending),
            'new_independent_recertifications':len(certified),
            'remaining_historical_removals_to_recertify':len(pending)-len(certified),
            'new_ids_sha256':id_digest(certified),'cap_histogram':dict(Counter(certified.values())),
            'certified_upper_bounds':certified}


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True)
    p.add_argument('--source',type=Path,default=ROOT/'xilon_history_audit/history.json.gz')
    a=p.parse_args()
    print(json.dumps(exact_mixed(a.db,a.source),indent=2,sort_keys=True))
