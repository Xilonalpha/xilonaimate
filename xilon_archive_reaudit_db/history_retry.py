"""Append exact terminal-head proofs without recrediting historical IDs."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
import lzma
from pathlib import Path
from history_heads import ROOT, root_scope,check,domain
from reconcile import digest,id_digest,need,readjson


def records(path):
    with lzma.open(path,'rt') as f:
        for l in f:yield json.loads(l)


def verify(path,scope):
    certified=set();counts=Counter()
    for rec in records(path):
        i=rec['id'];g=tuple(map(tuple,rec['head']));j=rec['first']
        need(i not in certified and scope.get(i)==(g,j),'bad proof ID or scope')
        need(len(g)==11 and 2<=j<11 and rec['status']=='closed' and rec['profile']=='colored'
             and rec['multiplicity']==1,'bad terminal proof profile')
        c=check(g,j,len(g),rec['proof'],raw=domain(g,'colored',j),threshold=512)
        need(sum(c.values())==rec['nodes'],'wrong exact node count')
        counts.update(c);certified.add(i)
    return certified,dict(counts),digest(path.read_bytes())


def replay(a):
    oldpath=Path(__file__).with_name('history-heads-receipt.json')
    old=readjson(oldpath)
    need(digest(a.prior.read_bytes())==old['archive_sha256'],'prior exact archive changed')
    scope,mixed=root_scope(a.db,a.source)
    prev={r['id'] for r in records(a.prior)}
    need(prev<=scope.keys() and len(prev)==old['new_independent_recertifications']
         and id_digest(prev)==old['new_ids_sha256'],'prior exact receipt differs')
    remaining={i:scope[i] for i in scope.keys()-prev}
    need(len(remaining)==old['remaining_historical_removals_to_recertify'],'bad prior remainder')
    seen=set();total=Counter();H=[]
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for f in [pool.submit(verify,p,remaining) for p in a.new]:
            ids,counts,sha=f.result()
            need(not seen&ids,'already-credited retry certificate')
            seen.update(ids);total.update(counts);H.append(sha)
    return dict(schema='xilon.historical-removal.terminal-retry.v1',previously_unverified=len(remaining),
                previous_receipt_sha256=digest(oldpath.read_bytes()),archives=H,
                new_ids_sha256=id_digest(seen),post_retry_ids_sha256=id_digest(remaining.keys()-seen),
                new_independent_recertifications=len(seen),replayed_nodes=sum(total.values()),
                remaining_historical_removals_to_recertify=len(remaining)-len(seen),node_types=dict(total))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('--db',type=Path,required=True)
    p.add_argument('--source',type=Path,default=ROOT/'xilon_history_audit/history.json.gz')
    p.add_argument('--prior',type=Path,default=Path(__file__).with_name('history-heads.xz'))
    p.add_argument('--new',nargs='+',required=True,type=Path)
    p.add_argument('--jobs',type=int,default=8)
    print(json.dumps(replay(p.parse_args()),sort_keys=True,indent=2))
