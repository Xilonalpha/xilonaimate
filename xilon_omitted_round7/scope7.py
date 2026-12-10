"""Authenticated residual after the round-five independently verified archive."""
from pathlib import Path
import hashlib,json,lzma,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_round6'
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
sys.path.insert(0,str(P))
import scope6  # Loads the pinned predecessor verifier's module paths.
PIN='507172d0ad0d53240e85038ab76bc9d476d2fded1c5951137e69948891fff45b'
SCOPE='4642862a9c236490abc970297a67cff13006305ed3cc631257cd81f8af5932dd'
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
        r=subprocess.check_output([sys.executable,str(P/'remaining6.py')],cwd=ROOT)
    if sha(r)!=SCOPE or SCOPE!=p['remaining_scope_sha256']:raise ValueError('wrong residual')
    return r,p
def inputs():
    r,p=resolve();I={}
    for l in r.splitlines():
        g,j,m=json.loads(l);k=tuple(map(tuple,g)),j
        if k in I or type(m) is not int or m<1:raise ValueError('bad inventory')
        I[k]=m
    if sum(I.values())!=22572 or len(I)!=10240:raise ValueError('wrong totals')
    return I,p['manifest_sha256'],set(),p
if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    (WORK/'open.jsonl').write_bytes(resolve()[0])
