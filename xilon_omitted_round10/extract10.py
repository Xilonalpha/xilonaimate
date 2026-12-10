"""Select each still-open key at most once, then balance replay by proof size."""
from scope10 import WORK,inputs,key
import argparse,json,lzma,sys
from pathlib import Path
from collections import Counter
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('--prefix',default='replay');a.add_argument('--known',action='append',type=Path,default=[])
a.add_argument('paths',nargs='+',type=Path);o=a.parse_args()
I,_,_,_=inputs()
K=set()
for p in o.known:
    with lzma.open(p,'rt') as f:K.update(key(json.loads(l)) for l in f)
G={};C=Counter()
for p in o.paths:
    if not p.stat().st_size:continue
    D=lzma.LZMADecompressor();a=D.decompress(p.read_bytes())
    for l in a[:a.rfind(b'\n')+1].splitlines():
        q=json.loads(l);k=key(q)
        if k not in I or k in K:continue
        if I[k]!=q['multiplicity'] or q['status']!='closed':raise ValueError(p)
        if k not in G or q['nodes']<G[k][0]:G[k]=(q['nodes'],l)
    print(p.name,len(G),flush=True)
B=[(0,[],i) for i in range(8)]
for n,l in sorted(G.values(),reverse=True):
    w,q,i=min(B,key=lambda r:r[0]);q.append(l);B[i]=w+n,q,i
for n,ls,i in B:(WORK/f'{o.prefix}-{i:02}.xz').write_bytes(lzma.compress(b''.join(l+b'\n' for l in ls),preset=3))
print(dict(heads=len(G),cases=sum(I[k] for k in G)),flush=True)
