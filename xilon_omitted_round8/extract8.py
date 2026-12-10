"""Select each still-open key at most once, then balance replay by proof size."""
from scope8 import WORK,inputs,key
import json,lzma,sys
from pathlib import Path
from collections import Counter
I,_,_,_=inputs()
G={};C=Counter()
for p in map(Path,sys.argv[1:]):
    if not p.stat().st_size:continue
    D=lzma.LZMADecompressor();a=D.decompress(p.read_bytes())
    for l in a[:a.rfind(b'\n')+1].splitlines():
        q=json.loads(l);k=key(q)
        if k not in I:continue
        if I[k]!=q['multiplicity'] or q['status']!='closed':raise ValueError(p)
        if k not in G or q['nodes']<G[k][0]:G[k]=(q['nodes'],l)
    print(p.name,len(G),flush=True)
B=[(0,[],i) for i in range(8)]
for n,l in sorted(G.values(),reverse=True):
    w,q,i=min(B,key=lambda r:r[0]);q.append(l);B[i]=w+n,q,i
for n,ls,i in B:(WORK/f'replay-{i:02}.xz').write_bytes(lzma.compress(b''.join(l+b'\n' for l in ls),preset=3))
print(dict(heads=len(G),cases=sum(I[k] for k in G)),flush=True)
