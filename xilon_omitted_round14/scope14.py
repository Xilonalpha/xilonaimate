"""Authenticated residual after the round-five independently verified archive."""
from pathlib import Path
import hashlib,json,lzma,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_round13'
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
sys.path.insert(0,str(P))
import scope13  # Loads the pinned predecessor verifier's module paths.
PIN='c0281100700f879f6b419f168b996061e4d3862cbe17614eb513b66af12f8603'
SCOPE='9ad3df14e36251855aec76d4da324510ab15e2121a134cf924c74ce6046e5696'
def sha(a):return hashlib.sha256(a).hexdigest()
def key(q):return tuple(map(tuple,q['head'])),q['first']
def resolve():
    a=PRIOR.read_bytes()
    if sha(a)!=PIN:raise ValueError('prior receipt mismatch')
    p=json.loads(a)
    k=WORK/'open.jsonl'
    z=WORK.parent/'certificates'/'remainder-input.jsonl.xz'
    if k.exists():r=k.read_bytes()
    elif z.exists():r=lzma.decompress(z.read_bytes())
    else:
        (P/'work').mkdir(exist_ok=True)
        r=subprocess.check_output([sys.executable,str(P/'remaining13.py')],cwd=ROOT)
    if sha(r)!=SCOPE or SCOPE!=p['remaining_scope_sha256']:raise ValueError('wrong residual')
    return r,p
def inputs():
    r,p=resolve();I={}
    for l in r.splitlines():
        g,j,m=json.loads(l);k=tuple(map(tuple,g)),j
        if k in I or type(m) is not int or m<1:raise ValueError('bad inventory')
        I[k]=m
    if sum(I.values())!=18330 or len(I)!=8099:raise ValueError('wrong totals')
    return I,p['manifest_sha256'],set(),p
if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    (WORK/'open.jsonl').write_bytes(resolve()[0])
