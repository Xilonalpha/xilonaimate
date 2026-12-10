"""Combine authenticated, already independently checked shards."""
import argparse,hashlib,json,lzma
from collections import Counter
from pathlib import Path
from scope10 import inputs, key, PIN as RECEIPT
def combine(out, pairs):
    I,d,K,_=inputs()
    P={}
    for result,archive in pairs:
        r=json.loads(result.read_bytes())
        if (r['archive_sha256']!=hashlib.sha256(archive.read_bytes()).hexdigest() or
            r['manifest_sha256']!=d or r['prior_receipt_sha256']!=RECEIPT):
            raise ValueError('incorrect replay provenance')
        G={}
        with lzma.open(archive,'rt') as f:
            for l in f:
                q=json.loads(l);k=key(q)
                if k in K or k in G or k not in I or I[k]!=q['multiplicity']:raise ValueError('replay shard scope')
                G[k]=l
        if sum(I[k] for k in G)!=r['verified_new_configurations'] or len(G)!=r['verified_new_heads']:
            raise ValueError('shard counts do not match')
        for k,l in G.items():P.setdefault(k,l)
    with lzma.open(out,'wt',preset=4) as f:
        for k in sorted(P):f.write(P[k])
    C=Counter();L=Counter();Z=Counter();F=Counter();nodes=0
    for k,l in P.items():
        C[len(k[0])]+=I[k]
        q=json.loads(l);Z[q['profile']]+=I[k];nodes+=q['nodes']
        S=[q['proof']]
        while S:
            trace,t=S.pop()
            F.update('mantissa-type-'+str(z[3]) for z in trace if z[3] in (11,12,13))
            if t in ('transport-dbm-empty','ratio-empty'):F[t]+=1
            if isinstance(t,list) and t[0]=='split':S.extend(t[3:5])
    R=sorted(I.keys()-K-P.keys());h=hashlib.sha256()
    for k in R:
        h.update((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode())
        L[len(k[0])]+=I[k]
    return dict(schema='xilon.omitted.round10.exact.v1',manifest_sha256=d,prior_receipt_sha256=RECEIPT,
                archive_sha256=hashlib.sha256(out.read_bytes()).hexdigest(),prior_open=sum(I[k] for k in I.keys()-K),
                verified_new_heads=len(P),verified_new_configurations=sum(C.values()),remaining=sum(L.values()),
                verified_cases_by_head_length=dict(C),remaining_cases_by_head_length=dict(L),
                credited_configurations_by_profile=dict(Z),verified_outer_nodes=nodes,remaining_heads=len(R),
                remaining_scope_sha256=h.hexdigest(),proof_features={k:F[k] for k in
                ('mantissa-type-11','mantissa-type-12','transport-dbm-empty','mantissa-type-13','ratio-empty')})
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('pairs',nargs='+',type=Path);p=a.parse_args()
    print(json.dumps(combine(p.out,zip(p.pairs[::2],p.pairs[1::2],strict=True)),indent=2,sort_keys=True))
