"""Externally immutable base and previous verified omitted closure."""
from pathlib import Path
import sys,json,lzma
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_reconcile'
sys.path.insert(0,str(P))
from scope import setup as base_scope,sha
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
PIN='b8d78bbe74e3d23b24d982f216fea016de7d4aaa8ba2705f5828870d1c212a09'
def inputs():
    I,d,K,P0,_=base_scope()
    a=Path(P/'work/final-combined.xz')
    if not a.exists():
        a=WORK/'prior.xz'
        a.write_bytes(b''.join(p.read_bytes() for p in sorted((P/'certificates').glob('verified-families.xz.part-*'))))
    z=json.loads(PRIOR.read_bytes())
    if not sha(a.read_bytes())==z['archive_sha256']==PIN:raise ValueError('prior archive differs')
    S=set()
    with lzma.open(a,'rt') as f:
        for l in f:
            x=json.loads(l);k=tuple(map(tuple,x['head'])),x['first']
            if k not in I or k in K or k in S or I[k]!=x['multiplicity']:raise ValueError('prior archive scope')
            S.add(k)
    if len(S)!=z['verified_new_heads'] or sum(I[k] for k in S)!=9743:raise ValueError('prior counts')
    K|=S
    if sum(I[k] for k in I.keys()-K)!=41029:raise ValueError('remainder differs')
    return I,d,K,z
if __name__=='__main__':
    I,d,K,z=inputs()
    with (WORK/'open.jsonl').open('w') as f:
        for k in sorted(I.keys()-K):f.write(json.dumps([*k,I[k]],separators=(',',':'))+'\n')
    print(z['remaining'])
