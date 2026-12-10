"""Combine complete independent shard checks of the cumulative frontier."""
from collections import Counter
import argparse
import hashlib
import json
from pathlib import Path
from apply import ROOT

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--archive',type=Path,required=True)
p.add_argument('checks',type=Path,nargs='+')
a=p.parse_args()
previous=json.loads((ROOT/'xilon_token_windows'/'receipt.json').read_text())
prior_completed=json.loads((ROOT/'xilon_sorted_rises'/'receipt.json').read_text())
Y={}; total=Counter(); covered=set(); max_gain=0
for file in a.checks:
    rows=file.read_text().splitlines()
    A=json.loads(rows[-1])
    if A['kind']!='receipt' or A['scan']!=-16 or A.get('packet_operands'):
        raise ValueError('incompatible cumulative check parameters')
    K=set(range(A['offset'],min(A['offset']+A['count'],87)))
    if K&covered or set(A['upper_by_id'])&set(Y):raise ValueError('overlapping check fragments')
    covered|=K;Y.update(A['upper_by_id'])
    for k in ('old_parent_cells','prior_case_parents','cumulative_parent_closures','leaves_tested',
              'leaves_with_positive_window','tightened_leaves','closed_leaves',
              'tighter_due_to_windows','closed_due_to_windows'):
        total[k]+=A[k]
    max_gain=max(max_gain,max(A['max_window_gains'].values(),default=0))
if covered!=set(range(87)) or set(Y)!=set(previous['upper_by_id'])-set(prior_completed['newly_proved_ids']):
    raise ValueError('incomplete frontier coverage')
if total['old_parent_cells']!=previous['remaining_cells']:
    raise ValueError('frozen frontier denominator changed')
cuts={i:[previous['upper_by_id'][i],v] for i,v in Y.items() if v<previous['upper_by_id'][i]}
print(json.dumps(dict(**total,active_parent_cells=total['old_parent_cells']-total['prior_case_parents'],
    remaining_registered_cases=len(Y),max_window_gain=max_gain,
    changed_case_bounds=cuts,best_active_upper=min(Y.values()),upper_by_id=Y,
    archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest()),indent=2,sort_keys=True))
