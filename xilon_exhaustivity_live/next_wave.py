"""Replay a new family archive, and subtract previously certified heads."""
import argparse
from collections import Counter
import json
from pathlib import Path
from types import SimpleNamespace
from union import keys, union
from family_heads import inventory, verify


def audit(a):
    M,digest=inventory(a.manifest)
    prior=union(SimpleNamespace(manifest=a.manifest, baseline=a.baseline,
        strict=a.strict, strict_receipt=a.strict_receipt, weak=a.old,
        weak_receipt=a.old_receipt))
    if json.loads(a.prior_union.read_text())!=json.loads(json.dumps(prior)):
        raise ValueError('previous union fails exact replay')
    new=[]
    candidates=set()
    for path in [a.new,*a.extra_archive]:
        r=verify(SimpleNamespace(archive=path),M,digest)
        current=keys(path,'head','first')
        if current&candidates:raise ValueError('duplicate heads in new archives')
        new.append(r)
        candidates.update(current)
    old=keys(a.strict,'g','j')|keys(a.old,'head','first')
    diff=candidates-old
    total=old|candidates
    count=lambda X:sum(M[k] for k in X)
    return dict(schema='xilon.second-rise.increment.v1',
        prior_union_sha256=[prior['strict_sha256'],prior['weak_sha256']],
        new_archive=new[0],
        extra_archives=new[1:],
        previous_open=prior['omitted_unresolved'],
        overlap_heads=len(candidates&old),
        newly_proved_heads=len(diff),
        newly_proved_cases=count(diff),
        all_proved_heads=len(total),
        all_proved_cases=count(total),
        remaining=sum(M.values())-count(total),
        new_heads_by_length=dict(Counter(len(g) for g,j in diff)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('manifest','baseline','strict','strict_receipt','old','old_receipt','prior_union','new'):
        p.add_argument(name,type=Path)
    p.add_argument('--extra-archive',type=Path,action='append',default=[])
    print(json.dumps(audit(p.parse_args()),indent=2,sort_keys=True))
