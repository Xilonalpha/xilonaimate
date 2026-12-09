"""Verify constructive witnesses by direct integer chronologies and sparse carries."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
from bands import evaluate,polys,sign,weight


def replay(ledger,prior,archive):
    state=json.loads(prior.read_text())
    if hashlib.sha256(ledger.read_bytes()).hexdigest()!=state['source_ledger_sha256']:
        raise ValueError('wrong source CSV')
    with ledger.open() as f:
        ids={r['id'] for r in csv.DictReader(f) if r['statut']!='EXCLUS'}
    ids-=set(state['ids'])|set(state['previous_ids'])
    verified={}
    nnull=0
    for row in map(json.loads,archive.read_text().splitlines()):
        ident=row['id']
        if ident not in ids or ident in verified:
            raise ValueError('unexpected or duplicate case')
        w=row['witness']
        if w is None:
            nnull+=1
            verified[ident]=None
            continue
        a,colour=ident.rsplit(':',1)
        g=json.loads(a)
        d=w['doubling_runs']
        gaps=w['gaps']
        if not len(g)==len(d)==len(gaps)==11 or any(type(i) is not int or i<0 for i in d+gaps):
            raise ValueError('bad witness')
        outputs=[]
        chain=[1]
        rises=[]
        blocks=[[] for _ in g]
        for t,(p,q) in enumerate(g):
            blocks[t].append(chain[-1])
            for _ in range(d[t]):
                chain.append(chain[-1]*2)
                blocks[t].append(chain[-1])
            u=chain[-1]
            peak=blocks[p][-1]
            # The minor shift is relative to the cumulative run total,
            # not to the major operand's bit length.
            k=sum(d[q:t+1])-gaps[t]
            if not 0<=k<len(blocks[q]):
                raise ValueError('bad minor copy')
            nxt=peak+blocks[q][k]
            if not u<nxt<2*u:
                raise ValueError('bad integer-chain order')
            if nxt.bit_length()>u.bit_length():
                rises.append(t+1)
            chain.append(nxt)
            outputs.append(nxt)
        v=chain[-1]
        if (len(chain)-1,v.bit_length()-1,rises,str(v),v.bit_count())!=(
                w['length'],w['level'],[int(colour)+1,11],w['terminal'],w['weight']):
            raise ValueError('stored record differs from integer-chain replay')
        if rises!=w['rises'] or w['length']-w['level']!=9:
            raise ValueError('stored record is not a nine-small-step realization')
        P=polys(g)
        for i,k,above in ((int(colour),1,False),(int(colour)+1,1,True),(10,2,False),(11,2,True)):
            cmp=sign(evaluate(P[i],gaps,k))
            if (cmp>=0)!=above:
                raise ValueError('sparse phase differs from integer-chain replay')
        if weight(evaluate(P[-1],gaps))!=v.bit_count():
            raise ValueError('sparse carries differ from integer-chain replay')
        verified[ident]=v.bit_count()
    if set(verified)!=ids:
        raise ValueError('missing rows')
    present={i:w for i,w in verified.items() if w is not None}
    return dict(registered_cases=len(ids),verified_realizations=len(present),
                no_witness_in_archive=nnull,maximum_observed_weight=max(present.values(),default=None),
                heaviest_ids=sorted(i for i,w in present.items() if w==max(present.values(),default=None)),
                more_than_512=sum(w>512 for w in present.values()),
                witness_sha256=hashlib.sha256(archive.read_bytes()).hexdigest())


if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--receipt',type=Path,required=True)
    a.add_argument('witnesses',type=Path)
    p=a.parse_args()
    print(json.dumps(replay(p.ledger,p.receipt,p.witnesses),indent=2,sort_keys=True))
