"""Authenticated residual after the round-five independently verified archive."""
from pathlib import Path
import hashlib,json,lzma,sys,subprocess
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_round14'
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
sys.path.insert(0,str(P))
import scope14  # Loads the pinned predecessor verifier's module paths.
PIN='98038c6eb21b950889703fe0c1f265971276a03fdf94f85c38c9e5a21594ce5b'
SCOPE='53bee03a41696f41dfd008bac23e3c0f7713d8adb330bd0da212dcb4cc2ded09'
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
        r=subprocess.check_output([sys.executable,str(P/'remaining14.py')],cwd=ROOT)
    if sha(r)!=SCOPE or SCOPE!=p['remaining_scope_sha256']:raise ValueError('wrong residual')
    return r,p
def inputs():
    r,p=resolve();I={}
    for l in r.splitlines():
        g,j,m=json.loads(l);k=tuple(map(tuple,g)),j
        if k in I or type(m) is not int or m<1:raise ValueError('bad inventory')
        I[k]=m
    if sum(I.values())!=17361 or len(I)!=7631:raise ValueError('wrong totals')
    return I,p['manifest_sha256'],set(),p
if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    (WORK/'open.jsonl').write_bytes(resolve()[0])
