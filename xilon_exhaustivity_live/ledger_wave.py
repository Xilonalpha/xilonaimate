"""Plan and replay complete family proofs against an append-only ledger."""
from argparse import ArgumentParser
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from union import keys
from family_heads import inventory,verify


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def old_digests(prior,foundation):
    p=json.loads(prior.read_text())
    if p['schema']=='xilon.second-rise.increment.v3':
        return p,p['all_archive_sha256']
    if p['schema']!='xilon.second-rise.increment.v2' or foundation is None:
        raise ValueError('unsupported previous ledger')
    if sha(foundation)!=p['previous_receipt_sha256']:
        raise ValueError('foundational receipt digest mismatch')
    b=json.loads(foundation.read_text())
    if b['schema']!='xilon.second-rise.increment.v1':
        raise ValueError('incorrect foundational receipt')
    return p,[*b['prior_union_sha256'],b['new_archive']['archive_sha256'],
              *(x['archive_sha256'] for x in b['extra_archives']),
              *(x['archive_sha256'] for x in p['new_archives'])]


def recover(a):
    I,digest=inventory(a.manifest)
    prior,H=old_digests(a.prior,a.foundation)
    if prior['manifest_sha256']!=digest or len(a.old)!=len(H):
        raise ValueError('prior ledger scope mismatch')
    known=set()
    for i,(path,h) in enumerate(zip(a.old,H)):
        if sha(path)!=h:raise ValueError('unexpected previous archive')
        known.update(keys(path,'g','j') if not i else keys(path,'head','first'))
    if (len(known)!=prior['all_proved_heads'] or sum(I[k] for k in known)!=prior['all_proved_cases']
        or sum(I.values())-sum(I[k] for k in known)!=prior['remaining']):
        raise ValueError('previous archive union mismatch')
    return I,digest,known,prior,H


def ordered_candidates(a,I,known):
    return sorted(((g,j,m) for (g,j),m in I.items() if len(g)==a.plan and (g,j) not in known),
                  key=lambda z:(-z[2],z[1],z[0]))


def replay(a,I,digest,known,prior,H):
    if a.jobs==1:
        records=[verify(SimpleNamespace(archive=p),I,digest) for p in a.new]
    else:
        with ProcessPoolExecutor(max_workers=a.jobs) as pool:
            tests=[pool.submit(verify,SimpleNamespace(archive=p),I,digest) for p in a.new]
            records=[t.result() for t in tests]
    S=set()
    for p,r in zip(a.new,records):
        K=keys(p,'head','first')
        if K&(S|known):raise ValueError('archive repeats previously counted heads')
        if a.length and any(len(g)!=a.length for g,j in K):
            raise ValueError('unexpected head length in archive')
        S.update(K);H.append(r['archive_sha256'])
    reduced=sum(I[k] for k in S)
    pending=Counter(len(g) for g,j in I.keys()-(known|S))
    return dict(schema='xilon.second-rise.increment.v3',manifest_sha256=digest,all_archive_sha256=H,
        previous_receipt_sha256=sha(a.prior),previous_open=prior['remaining'],new_archives=records,
        newly_proved_heads=len(S),newly_proved_cases=reduced,all_proved_heads=len(known|S),
        all_proved_cases=prior['all_proved_cases']+reduced,remaining=prior['remaining']-reduced,
        open_heads_by_length=dict(pending))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('--foundation',type=Path)
    p.add_argument('--old',type=Path,nargs='+',required=True)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument('--plan',type=int);mode.add_argument('--new',nargs='+',type=Path)
    p.add_argument('--jobs',type=int,default=1);p.add_argument('--length',type=int)
    a=p.parse_args()
    if a.jobs<1:p.error('jobs must be positive')
    inputs=recover(a)
    if a.plan:
        for g,j,m in ordered_candidates(a,inputs[0],inputs[2]):
            print(json.dumps([g,j,m],separators=(',',':')))
    else:print(json.dumps(replay(a,*inputs),sort_keys=True,indent=2))
