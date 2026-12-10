"""Combine independently replayed, disjoint fragment receipts."""
import collections
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
source=json.loads((ROOT/'xilon_affine_packets'/'receipt.json').read_text())
docs=[json.loads(Path(p).read_text()) for p in sys.argv[1:]]
U={}; S=collections.Counter(); closed=[]; cells=remain=0
for d in docs:
    if (set(d['upper_by_id'])&set(U)
            or (d['archive_sha256'],d['extra_sha256'])!=(docs[0]['archive_sha256'],docs[0]['extra_sha256'])):
        raise ValueError('overlapping or incompatible fragments')
    U.update(d['upper_by_id']); S.update(d['counts']); closed.extend(d['closed_ids'])
    cells+=d['source_cells']; remain+=d['remaining_cells']
if cells!=source['remaining_original_cells'] or set(U)!=set(source['upper_by_id']):
    raise ValueError('incomplete fragments')
print(json.dumps(dict(source_cells=cells,counts=dict(S),remaining_cells=remain,closed_ids=sorted(closed),
    prior_best=min(source['upper_by_id'].values()),best_upper=min(U.values()),upper_by_id=U,
    improved_bounds=sum(v<source['upper_by_id'][i] for i,v in U.items()),
    archive_sha256=docs[0]['archive_sha256'],extra_sha256=docs[0]['extra_sha256']),indent=2,sort_keys=True))
