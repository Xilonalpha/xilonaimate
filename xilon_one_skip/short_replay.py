"""Reproduce the 71 closures by a two-sum inequality, without other proofs."""
import argparse,csv,hashlib,json
from pathlib import Path

def check(ledger,prior,receipt=None):
    before=json.loads(prior.read_text())
    known=set(before['previous_ids'])|set(before['ids'])
    rawhash=hashlib.sha256(ledger.read_bytes()).hexdigest()
    if rawhash!=before['source_ledger_sha256']:raise ValueError('ledger digest mismatch')
    with ledger.open() as f:
        rows=[r for r in csv.DictReader(f) if r['statut']!='EXCLUS' and r['id'] not in known]
    if len(rows)!=158:raise ValueError('unexpected residual size')
    ids=[]
    for r in rows:
        ident=r['id']
        a,color=ident.rsplit(':',1)
        g=json.loads(a)
        if not (len(g)==11 and 1<=int(color)<=9 and all(0<=b<=p<=i for i,(p,b) in enumerate(g))):
            raise ValueError('invalid registered graph')
        skips=[i for i,(p,b) in enumerate(g) if p!=i]
        if len(skips)!=1 or not 1<=skips[0]<10:raise ValueError('not a single interior omission')
        i=skips[0]
        if g[i-1]==[i-1,i-1] and g[i][0]==i-1 and g[i][1]<i-1:
            ids.append(ident)
    if receipt is not None:
        d=json.loads(receipt.read_text())
        if set(d['ids'])!=set(ids) or set(d['previous_ids'])!=known:
            raise ValueError('short proof and cycle certificate differ')
    return dict(preceding_open=len(rows),new_exclusions=len(ids),remaining=len(rows)-len(ids),ids=sorted(ids))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--receipt',type=Path)
    p=a.parse_args()
    print(json.dumps(check(p.ledger,p.prior,p.receipt),sort_keys=True))
