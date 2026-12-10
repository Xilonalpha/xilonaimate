"""Credit independently replayed full-ID closures on the 83-case source."""
from collections import Counter
import hashlib
import json
from pathlib import Path
from mass import ROOT,inputs,target_cases,read_records
from model import chain

p=inputs()
p.add_argument('--proofs',nargs='+',type=Path,required=True)
p.add_argument('--checks',nargs='+',type=Path,required=True)
p.add_argument('--only',nargs='+')
a=p.parse_args()
found={}
digests={}
for f in a.proofs:
    digest=hashlib.sha256(f.read_bytes()).hexdigest()
    if digest in digests:raise ValueError('duplicate proof archive')
    k={r['id'] for r in read_records(f)}
    if not k or set(found)&k:raise ValueError('overlapping proof archives')
    digests[digest]=k
    found.update({i:digest for i in k})
verified={};n={};stats=Counter()
for f in a.checks:
    d=json.loads(f.read_text()); sha=d['archive_sha256']
    if sha not in digests or set(d['partitions_by_id'])!=set(d['verified_ids']):
        raise ValueError('receipt/archive scope mismatch')
    for i in d['verified_ids']:
        if i not in digests[sha] or i in verified:
            raise ValueError('duplicate or unknown verified result')
        verified[i]=sha;n[i]=d['partitions_by_id'][i]
    stats.update(d['proof_stats'])
if verified!=found:raise ValueError('replay omitted a case')
G={i:(g,j,start,old,seed) for i,g,j,start,old,seed in target_cases(a)}
if len(G)!=83 or not set(verified)<=set(G):
    raise ValueError('wrong active frontier')
details={}
for i in verified:
    g,j,start,old,seed=G[i]
    C,V,rises,d=chain(g,j,seed)
    P=(len(g),) if start==len(g) else tuple(range(start+1,len(g)+1))
    details[i]=dict(previous_upper=old,upper_weight=512,
        sorted_suffix_length=len(g)-start,crossing_positions=P,
        verified_example_weight=C[-1].bit_count(),certified_slices=n[i])
remain=set(G)-set(verified)
print(json.dumps(dict(source_independent_open=len(G),newly_proved_ids=sorted(verified),
    remaining=len(remain),best_remaining_upper=min((G[i][3] for i in remain),default=None),
    proof_stats=dict(stats),verified_details=details,archives=sorted(digests),
    scope='registered eleven-operation configurations, exact colored phases'),indent=2,sort_keys=True))
