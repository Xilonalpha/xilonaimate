"""Authenticate the round-four residual and recover completed records."""
import hashlib,json,lzma,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
P=ROOT/'xilon_omitted_round4'
sys.path.insert(0,str(P))
from scope4 import inputs as prior_scope
WORK=Path(__file__).parent/'work'
PRIOR=P/'receipt.json'
ARCHIVE='c0bcb4944175b2fa04f1d3aa19c97080a53dca30f8d33b03353d946247597c01'
RECEIPT='0a797647ebed417899efe14c047be14129ac1433fa4107cf98123ab9e17efe26'
RESIDUAL='4473f953629c51ffd778b616db31f7f7aea33204cecf19f9bc63e9a584c84f02'
def sha(a):return hashlib.sha256(a).hexdigest()
def key(q):return tuple(map(tuple,q['head'])),q['first']
def receipt():
    a=PRIOR.read_bytes()
    if sha(a)!=RECEIPT:raise ValueError("wrong round-four receipt")
    return json.loads(a)
def rebuild():
    I,d,K,_=prior_scope()
    z=receipt()
    p=P/'work/final.xz'
    a=p.read_bytes() if p.exists() else b''.join(x.read_bytes() for x in sorted((P/'certificates').glob('verified-families.xz.part-*')))
    if sha(a)!=ARCHIVE or z['archive_sha256']!=ARCHIVE:raise ValueError('bad round-four archive')
    S=set()
    for line in lzma.decompress(a).splitlines():
        q=json.loads(line);k=key(q)
        if k not in I or k in K or k in S or I[k]!=q['multiplicity'] or q['status']!='closed':raise ValueError('bad prior key')
        S.add(k)
    if len(S)!=7144 or sum(I[k] for k in S)!=8081:raise ValueError('bad prior totals')
    return b''.join((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode() for k in sorted(I.keys()-(K|S)))
def inputs():
    z=receipt()
    p=WORK/'open.jsonl';q=WORK.parent/'certificates/remainder-input.jsonl.xz'
    a=p.read_bytes() if p.exists() else lzma.decompress(q.read_bytes()) if q.exists() else rebuild()
    if sha(a)!=RESIDUAL or z['remaining_scope_sha256']!=RESIDUAL:raise ValueError('bad residual digest')
    I={}
    for l in a.splitlines():
        g,j,m=json.loads(l);k=(tuple(map(tuple,g)),j)
        if k in I or type(m) is not int or m<1:raise ValueError('bad scope record')
        I[k]=m
    if sum(I.values())!=26950 or len(I)!=14354 or z['remaining']!=26950:raise ValueError('bad residual totals')
    return I,z['manifest_sha256'],set(),z
if __name__=='__main__':
    WORK.mkdir(exist_ok=True)
    (WORK/'open.jsonl').write_bytes(rebuild())
    I,_,_,_=inputs()
    for mask in ('copy-grid-700-*.xz','copy-grid-3200-*.xz'):
        for p in sorted((P/'work').glob(mask)):
            if not p.stat().st_size:continue
            a=lzma.LZMADecompressor().decompress(p.read_bytes())
            with lzma.open(WORK/('recover-'+p.name),'wb',preset=3) as f:
                n=0
                for l in a[:a.rfind(b'\n')+1].splitlines():
                    if key(json.loads(l)) in I:f.write(l+b'\n');n+=1
            print(p.name,n)
