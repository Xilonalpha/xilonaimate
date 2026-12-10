"""Verify both frozen head archives and count their union exactly once."""
import argparse
from collections import Counter
import json
import lzma
from pathlib import Path
from types import SimpleNamespace
from close_families import audit, carrier
from family_heads import verify


def keys(path, graph, rise):
    with lzma.open(path,'rt') as f:
        out=[(tuple(map(tuple,r[graph])),r[rise]) for line in f for r in [json.loads(line)]]
    if len(set(out))!=len(out): raise ValueError('duplicate archived head')
    return set(out)


def union(a):
    receipt=json.loads(a.baseline.read_text())
    C=carrier(a.manifest,receipt)
    sha=receipt['omitted_open_sha256']
    strong=audit(SimpleNamespace(archive=a.strict),C)
    weak=verify(SimpleNamespace(archive=a.weak),C,sha)
    for result,path in ((strong,a.strict_receipt),(weak,a.weak_receipt)):
        if json.loads(path.read_text())!=json.loads(json.dumps(result)):
            raise ValueError('frozen archive replay differs from receipt')
    S=keys(a.strict,'g','j'); W=keys(a.weak,'head','first')
    def sizes(x):
        return dict(heads=len(x),omitted_configurations=sum(C[k] for k in x))
    both=S|W
    return dict(schema='xilon.second-rise.head-union.v1',
                 manifest_sha256=sha,strict_sha256=strong['archive_sha256'],
                 weak_sha256=weak['archive_sha256'],
                 strict=sizes(S),weak=sizes(W),overlap=sizes(S&W),
                 strict_only=sizes(S-W),weak_only=sizes(W-S),union=sizes(both),
                 omitted_unresolved=sum(C.values())-sum(C[k] for k in both),
                 closed_heads_by_length=dict(Counter(len(g) for g,j in both)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('manifest','baseline','strict','strict_receipt','weak','weak_receipt'):
        p.add_argument(name,type=Path)
    print(json.dumps(union(p.parse_args()),indent=2,sort_keys=True))
