"""Authenticated published remainder and newly discovered shard snapshots."""
from pathlib import Path
import sys,json,lzma
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_round2'
sys.path.insert(0,str(P))
from scope2 import inputs as base_scope,sha
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
PIN='8bf88046d7068d124c0f056d8f65c8c4314e7c46f64f0819708ad8c7cc3b993b'
def inputs():
    I,d,K,_=base_scope()
    a=P/'work/final.xz'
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
    if len(S)!=z['verified_new_heads'] or sum(I[k] for k in S)!=2462:raise ValueError('prior counts')
    K|=S
    if sum(I[k] for k in I.keys()-K)!=38567:raise ValueError('remainder differs')
    return I,d,K,z
if __name__=='__main__':
    I,d,K,z=inputs();R=I.keys()-K
    with (WORK/'open.jsonl').open('w') as f:
        for k in sorted(R):f.write(json.dumps([*k,I[k]],separators=(',',':'))+'\n')
    for s in sorted((P/'work').glob('islands-1600-*.xz')):
        b=s.read_bytes()
        if not b:continue
        a=lzma.LZMADecompressor().decompress(b)
        n=0
        with lzma.open(WORK/('recover-'+s.name),'wt',preset=3) as f:
            for l in a[:a.rfind(b'\n')+1].splitlines():
                x=json.loads(l);k=tuple(map(tuple,x['head'])),x['first']
                if k in R:
                    f.write(l.decode()+'\n');n+=1
        print(s.name,n,flush=True)
