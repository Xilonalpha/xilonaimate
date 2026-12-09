"""Reconcile disjoint independent replays against one frozen input ledger."""
import argparse,csv,hashlib,json
from collections import Counter
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--ledger',type=Path,required=True)
p.add_argument('--archive',type=Path,required=True)
p.add_argument('--residual',type=Path)
p.add_argument('receipts',nargs='+',type=Path)
args=p.parse_args()
prior=None;remaining=None;ids=set();families={};nodes=Counter();source_proofs=0;former=0;total=0
ledger_hash=hashlib.sha256(args.ledger.read_bytes()).hexdigest()
for file in args.receipts:
    r=json.loads(file.read_text())
    old=set(r['previous_ids'])
    if prior is None:prior=old;remaining=r['preceding_open']
    assert (old,ledger_hash,remaining)==(prior,r['source_ledger_sha256'],r['preceding_open'])
    patch=set(r['ids'])
    assert len(patch)==r['new_exclusions'] and not (ids&patch or old&patch)
    ids.update(patch)
    for f in r['families']:
        q=tuple(f['parents'])
        assert q not in families
        families[q]=f
    nodes.update(r['nodes']);source_proofs+=r['source_proofs']
    former+=r['former_conditional_reproved'];total+=r['total_family_ids']
archive_count=0;archive_nodes=Counter();endpoints=set()
with open(args.archive) as f:
    for line in f:
        q=json.loads(line);archive_count+=1;archive_nodes.update(q['types'])
        if len(q['parents'])==11:endpoints.add(tuple(q['parents']))
assert archive_count==source_proofs and nodes==archive_nodes and endpoints==families.keys()
with args.ledger.open() as f:
    live=[r for r in csv.DictReader(f) if r['statut']!='EXCLUS']
assert len(live)==2448 and len(live)-len(prior)==remaining
pool={r['id'] for r in live}
assert prior|ids<=pool
left=[r for r in live if r['id'] not in prior|ids]
audit=Counter();places=Counter();terminal=0
for row in left:
    g=json.loads(row['id'].rsplit(':',1)[0])
    omit=[i+1 for i,t in enumerate(g) if max(t)!=i]
    audit[len(omit)]+=1
    if len(omit)==1:places[omit[0]]+=1
    terminal+=int(11 in omit)
if args.residual:
    args.residual.write_text(json.dumps(dict(total=len(left),latest=audit[0],
                 nonlatest=len(left)-audit[0],number_of_omissions=dict(audit),
                 single_omission_at=dict(places),terminal_nonlatest=terminal),sort_keys=True)+'\n')
print(json.dumps(dict(preceding_open=remaining,source_ledger_sha256=ledger_hash,
                      previous_ids=sorted(prior),new_exclusions=len(ids),
                      remaining=len(left),total_family_ids=total,
                      former_conditional_reproved=former,
                      families=[families[q] for q in sorted(families)],
                      source_proofs=source_proofs,nodes=dict(nodes),ids=sorted(ids)),sort_keys=True))
