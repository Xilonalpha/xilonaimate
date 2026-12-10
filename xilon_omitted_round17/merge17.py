"""Combine independently checked, digest-pinned replay parcels."""
import argparse,json,lzma
from collections import Counter
from pathlib import Path
from scope17 import inputs,key,PIN,sha
from replay17 import validate

def merge(dest,pairs):
    I,d,K,P=inputs();Q={};X=Counter();L=Counter();Z=Counter();N=0;C={};S={}
    for rp,ap in pairs:
        r=json.loads(rp.read_bytes());a=ap.read_bytes()
        if sha(a)!=r['archive_sha256'] or r['prior_receipt_sha256']!=PIN or r['manifest_sha256']!=d:
            raise ValueError('bad parcel provenance')
        M={}
        with lzma.open(__import__('io').BytesIO(a),'rt') as f:
            for l in f:
                q=json.loads(l);k=key(q)
                if k in K or k in M or k not in I or q['multiplicity']!=I[k] or q.get('status')!='closed':
                    raise ValueError('bad parcel scope')
                M[k]=l
        if sum(I[k] for k in M)!=r['verified_new_configurations'] or len(M)!=r['verified_new_heads']:
            raise ValueError('bad parcel size')
        for k,l in M.items():Q.setdefault(k,l)
    with lzma.open(dest,'wt',preset=4) as f:
        for k,l in sorted(Q.items()):
            q=json.loads(l);X[len(k[0])]+=I[k];Z[q['profile']]+=I[k];N+=q['nodes']
            if validate(q,k,C,S)!=q['nodes']:
                raise ValueError('bad composed coverage')
            f.write(l)
    R=sorted(I.keys()-K-Q.keys())
    data=b''.join((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode() for k in R)
    for k in R:L[len(k[0])]+=I[k]
    return dict(schema='xilon.omitted.round17.exact.v1',manifest_sha256=d,prior_receipt_sha256=PIN,archive_sha256=sha(dest.read_bytes()),
                prior_open=P['remaining'],verified_new_heads=len(Q),verified_new_configurations=sum(X.values()),
                remaining=sum(L.values()),verified_cases_by_head_length=dict(X),remaining_cases_by_head_length=dict(L),
                credited_configurations_by_profile=dict(Z),verified_outer_nodes=N,unique_verified_children=len(C)+len(S),
                unique_child_nodes=sum(C.values())+sum(S.values()),remaining_scope_sha256=sha(data),remaining_heads=len(R))

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('pairs',nargs='+',type=Path);o=a.parse_args()
    print(json.dumps(merge(o.out,zip(o.pairs[::2],o.pairs[1::2],strict=True)),indent=2,sort_keys=True))
