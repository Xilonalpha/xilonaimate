"""Authenticated published remainder and newly discovered shard snapshots."""
from pathlib import Path
import sys,json,lzma
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_round3'
sys.path.insert(0,str(P))
from scope3 import inputs as base_scope,sha
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
PIN='4c43cafff4680408313f6223e2995b4499eb90e0acfceb112fa4bc6547227c0e'
PRIOR_SHA="72065f804f860fa5bcc9a70ab194e3510163aa768c444a8a7e1fa3b943043a97"
def rebuild():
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
    if len(S)!=z['verified_new_heads'] or sum(I[k] for k in S)!=3536:raise ValueError('prior counts')
    K|=S
    if sum(I[k] for k in I.keys()-K)!=35031:raise ValueError('remainder differs')
    return I,d,K,z
def inputs():
    raw=PRIOR.read_bytes()
    if sha(raw)!=PRIOR_SHA:raise ValueError('prior receipt differs')
    z=json.loads(raw)
    cache=WORK/'open.jsonl'
    package=WORK.parent/'certificates'/'remainder-input.jsonl.xz'
    if cache.exists():data=cache.read_bytes()
    elif package.exists():data=lzma.decompress(package.read_bytes())
    else:return rebuild()
    if sha(data)!=z['remaining_scope_sha256']:raise ValueError('remaining family manifest differs')
    I={}
    for l in data.splitlines():
        g,j,m=json.loads(l);k=tuple(map(tuple,g)),j
        if k in I or type(m) is not int or m<1:raise ValueError('invalid remaining records')
        I[k]=m
    if sum(I.values())!=z['remaining'] or len(I)!=z['remaining_heads']:raise ValueError('remaining counts differ')
    return I,z['manifest_sha256'],set(),z
if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--regenerate',action='store_true');o=a.parse_args()
    I,d,K,z=(rebuild if o.regenerate else inputs)();R=I.keys()-K
    with (WORK/'open.jsonl').open('w') as f:
        for k in sorted(R):f.write(json.dumps([*k,I[k]],separators=(',',':'))+'\n')
    for s in sorted((P/'work').glob('copy-dynamic-1500-*.xz')):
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
