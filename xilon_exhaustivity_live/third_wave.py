"""Replay new phase-head certificates against a hash-bound prior ledger."""
from argparse import ArgumentParser
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from union import keys
from family_heads import inventory,verify


def replay(a):
    I,digest=inventory(a.manifest)
    prior=json.loads(a.prior.read_text())
    if prior['schema']!='xilon.second-rise.increment.v1':
        raise ValueError('unexpected prior ledger')
    receipt_archives=[prior['new_archive'],*prior['extra_archives']]
    if any(x['manifest_sha256']!=digest for x in receipt_archives):
        raise ValueError('prior ledger uses a different inventory')
    SHAs=[*prior['prior_union_sha256'],*(x['archive_sha256'] for x in receipt_archives)]
    if len(SHAs)!=len(a.old):raise ValueError('prior archive list incomplete')
    solved=set()
    for i,(p,H) in enumerate(zip(a.old,SHAs)):
        if hashlib.sha256(p.read_bytes()).hexdigest()!=H:
            raise ValueError('prior archive differs from verified ledger')
        solved.update(keys(p,'g','j') if not i else keys(p,'head','first'))
    case_count=lambda ks:sum(I[k] for k in ks)
    if (len(solved)!=prior['all_proved_heads'] or case_count(solved)!=prior['all_proved_cases']
        or sum(I.values())-case_count(solved)!=prior['remaining']):
        raise ValueError('prior union count mismatch')
    additions=set()
    if a.jobs==1:
        certs=[verify(SimpleNamespace(archive=p),I,digest) for p in a.new]
    else:
        with ProcessPoolExecutor(max_workers=a.jobs) as pool:
            tasks=[pool.submit(verify,SimpleNamespace(archive=p),I,digest) for p in a.new]
            certs=[task.result() for task in tasks]
    for p in a.new:
        K=keys(p,'head','first')
        if K&(solved|additions):raise ValueError('an old head cannot be credited again')
        additions.update(K)
    pending_by_length=Counter()
    for g,j in I.keys()-(solved|additions):
        pending_by_length[len(g)]+=1
    return dict(schema='xilon.second-rise.increment.v2',manifest_sha256=digest,
                previous_receipt_sha256=hashlib.sha256(a.prior.read_bytes()).hexdigest(),
                previous_open=prior['remaining'],new_archives=certs,
                newly_proved_heads=len(additions),newly_proved_cases=case_count(additions),
                all_proved_heads=len(solved|additions),
                all_proved_cases=case_count(solved|additions),
                remaining=prior['remaining']-case_count(additions),
                open_heads_by_length=dict(pending_by_length))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    p.add_argument('prior',type=Path)
    p.add_argument('--old',type=Path,nargs='+',required=True)
    p.add_argument('--new',type=Path,nargs='+',required=True)
    p.add_argument('--jobs',type=int,default=1)
    a=p.parse_args()
    if a.jobs<1:p.error('jobs must be positive')
    print(json.dumps(replay(a),indent=2,sort_keys=True))
