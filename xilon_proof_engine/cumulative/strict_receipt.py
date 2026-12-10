"""Combine independent strict prefix and terminal replays."""
import argparse
import hashlib
import json
from pathlib import Path
from collections import Counter
from apply import ROOT,unpack

p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--early-check',type=Path,required=True)
p.add_argument('--early-proof',type=Path,required=True)
p.add_argument('--terminal',type=Path,nargs='+',required=True)
p.add_argument('--archive',type=Path,nargs='+',required=True)
a=p.parse_args()
old=json.loads((ROOT/'xilon_sorted_rises'/'receipt.json').read_text())
target,=old['newly_proved_ids']
E=json.loads(a.early_check.read_text())
if E['archive_sha256']!=hashlib.sha256(a.early_proof.read_bytes()).hexdigest():
    raise ValueError('wrong strict early archive')
prefixes=set()
for v in unpack(a.early_proof):
    if v['id']!=target or v['status']!='closed' or v['threshold']!=(1<<(v['prefix']-2))-1:
        raise ValueError('invalid strict early proof threshold')
    prefixes.add(v['prefix'])
if prefixes!=set(range(6,11)) or E['closed_prefixes_per_case']!={target:5}:
    raise ValueError('incomplete early proof')
S=Counter()
seen=set()
archives={hashlib.sha256(f.read_bytes()).hexdigest() for f in a.archive}
if len(archives)!=4:raise ValueError('need four distinct terminal archives')
loc=set()
for q in a.terminal:
    x=json.loads(q.read_text())
    if x['shards']!=4 or x['shard'] in seen or x['archive_sha256'] not in archives or x['archive_sha256'] in loc:
        raise ValueError('incompatible strict terminal shards')
    seen.add(x['shard']);loc.add(x['archive_sha256']);S.update(x['stats'])
if seen!=set(range(4)) or S['pending'] or S['remaining_to_gmp']!=S['GMP_closed']+S['linear_closed']:
    raise ValueError('incomplete terminal strict proof')
if S['ordinary']+S['cumulative_caps']+S['GMP_closed']+S['linear_closed']!=S['partition']:
    raise ValueError('lost branches')
print(json.dumps(dict(id=target,upper_weight=511,lower_observed=old['verified_details'][target]['verified_example_weight'],
    remaining_registered_cases=old['remaining'],early_positions=sorted(prefixes),
    strict_terminal_stats=dict(S),terminal_archive_digests=sorted(archives)),indent=2,sort_keys=True))
