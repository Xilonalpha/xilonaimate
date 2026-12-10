"""Credit only new complete IDs backed by independently replayed partitions."""
from pathlib import Path
import hashlib
import json
from sorted_rises import suffix
from layer import ROOT,inputs,tables
from model import chain

p=inputs()
p.add_argument('--proofs',type=Path,nargs='+',required=True)
p.add_argument('--checks',type=Path,nargs='+',required=True)
a=p.parse_args()
old=json.loads((ROOT/'xilon_sorted_rises'/'receipt.json').read_text())
bounds=json.loads((ROOT/'xilon_proof_engine'/'cumulative'/'receipt.json').read_text())
checked=set(old['newly_proved_ids'])
G,_,_,_,W=tables(a)
if len(G)-len(checked)!=old['remaining'] or set(bounds['upper_by_id'])!=set(G)-checked:
    raise ValueError('incompatible independent frontier')
if len(a.proofs)!=len(a.checks):
    raise ValueError('missing proof or receipt')
done={};digests=set()
for cert,receipt in zip(a.proofs,a.checks):
    dig=hashlib.sha256(cert.read_bytes()).hexdigest()
    d=json.loads(receipt.read_text())
    if dig in digests or d['archive_sha256']!=dig:
        raise ValueError('different replay archive')
    digests.add(dig)
    if not d['complete_cases']:
        raise ValueError('no new complete case')
    for i in d['complete_cases']:
        if i not in G or i in checked or i in done:
            raise ValueError('case was not a new independent result')
        g,j=G[i]; end=suffix(g,j)
        if d['per_case_complete_prefixes'][i]!=list(range(end+1,len(g)+1)):
            raise ValueError('incomplete sorted crossing positions')
        C,_,rises,_=chain(g,j,W[i]['gaps'])
        done[i]=dict(upper_weight=512,previous_upper=bounds['upper_by_id'][i],observed_weight=C[-1].bit_count(),
                     first_rise=j,commuting_tail_size=len(g)-end,
                     sorted_crossings=list(range(end+1,len(g)+1)))
remaining=set(bounds['upper_by_id'])-set(done)
print(json.dumps(dict(source_independent_open=old['remaining'],newly_proved_ids=sorted(done),
    remaining=len(remaining),best_remaining_upper=min(bounds['upper_by_id'][i] for i in remaining),
    verified_details=done,certificate_digests=sorted(digests),
    scope='registered eleven-operation graphs with fixed first and original second-rise positions'),
    indent=2,sort_keys=True))
