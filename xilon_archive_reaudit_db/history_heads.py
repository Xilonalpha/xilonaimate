"""Re-certify disjoint historical IDs by exact terminal-head replay."""
import argparse
from collections import Counter
import gzip
import json
import lzma
from pathlib import Path
from history_mixed import ROOT, exact_mixed
from reconcile import digest,id_digest,need,readjson
from audit import checked
from family_heads import domain
from check_head import check


def root_scope(db,source):
    path=Path(__file__).with_name('history-mixed-receipt.json')
    mixed=readjson(path)
    need(mixed==json.loads(json.dumps(exact_mixed(db,source))),
         'mixed history receipt fails replay')
    pure=readjson(path.with_name('history-quotient-receipt.json'))
    earlier=set(pure['certified_upper_bounds'])|set(mixed['certified_upper_bounds'])
    hist=json.loads(gzip.decompress(source.read_bytes()))['records']
    scope={}
    for i,r in hist.items():
        name,phase=i.rsplit(':',1)
        graph=tuple(map(tuple,json.loads(name))); j=int(phase)+1
        dom=any(p1>=p2 and q1>q2 for idx,(p2,q2) in enumerate(graph) for p1,q1 in graph[:idx])
        if i in earlier or dom or r['independent_certificate'] is not None or checked(graph,(j,len(graph)),True)!='open':
            continue
        scope[i]=(graph,j)
    need(len(scope)==mixed['remaining_historical_removals_to_recertify'],
         'wrong historical remainder')
    need(id_digest(set(scope)|set(mixed['certified_upper_bounds']))==mixed['incoming_ids_sha256'],
         'history head scope checksum mismatch')
    return scope,mixed


def replay(db,source,archive):
    scope,mixed=root_scope(db,source)
    path=Path(__file__).with_name('history-mixed-receipt.json')
    solved=set();stats=Counter()
    with lzma.open(archive,'rt') as f:
        for l in f:
            q=json.loads(l);i=q['id'];g=tuple(map(tuple,q['head']));j=q['first']
            need(i not in solved and scope.get(i)==(g,j) and len(g)==11 and 2<=j<11,
                 'unexpected or already-credited historical head')
            need(q['status']=='closed' and q['profile']=='colored' and q['multiplicity']==1,
                 'wrong terminal proof profile')
            replayed=check(g,j,len(g),q['proof'],raw=domain(g,'colored',j),threshold=512)
            need(sum(replayed.values())==q['nodes'],'terminal head replay size mismatch')
            stats.update(replayed);solved.add(i)
    return {'schema':'xilon.historical-removal.terminal-heads.v1',
            'scope':'historical removals only; direct exact bound at second rise, operation 11',
            'db_sha256':mixed['db_sha256'],'mixed_receipt_sha256':digest(path.read_bytes()),
            'archive_sha256':digest(archive.read_bytes()),'previously_unverified':len(scope),
            'new_independent_recertifications':len(solved),
            'remaining_historical_removals_to_recertify':len(scope)-len(solved),
            'new_ids_sha256':id_digest(solved),'replayed_nodes':sum(stats.values()),'node_types':dict(stats)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True)
    p.add_argument('--source',type=Path,default=ROOT/'xilon_history_audit/history.json.gz')
    p.add_argument('--archive',type=Path,default=Path(__file__).with_name('history-heads.xz'))
    a=p.parse_args()
    print(json.dumps(replay(a.db,a.source,a.archive),indent=2,sort_keys=True))
