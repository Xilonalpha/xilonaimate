"""Reconstruct the residual after the published ledger without double counts."""
import json,lzma,sys
from pathlib import Path
from scope18 import WORK,inputs,key,sha
I,_,K,_=inputs()
r=json.loads((WORK.parent/'receipt.json').read_bytes())
if len(sys.argv)>1:a=Path(sys.argv[1]).read_bytes()
else:
 from tempfile import TemporaryDirectory
 from proof_pool18 import expand
 Z=WORK.parent/'certificates'
 v=b''.join(p.read_bytes() for p in sorted(Z.glob('verified-proof-pool.xz.part-*')))
 if not v or r['proof_pool_sha256']!=sha(v):raise ValueError('bad proof-pool transport')
 with TemporaryDirectory() as td:
  x=Path(td)/'pool.xz';y=Path(td)/'archive.xz'
  x.write_bytes(v);expand(x,y);a=y.read_bytes()

if r['archive_sha256']!=sha(a):raise ValueError('bad verified archive')
S=set()
for line in lzma.decompress(a).splitlines():
 q=json.loads(line);k=key(q)
 if k in K or k in S or k not in I or q['multiplicity']!=I[k] or q['status']!='closed':raise ValueError('bad proof scope')
 S.add(k)
if len(S)!=r['verified_new_heads'] or sum(I[k] for k in S)!=r['verified_new_configurations']:raise ValueError('bad proof counts')
R=sorted(I.keys()-K-S)
z=b''.join((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode() for k in R)
if len(R)!=r['remaining_heads'] or sum(I[k] for k in R)!=r['remaining'] or sha(z)!=r['remaining_scope_sha256']:raise ValueError('bad complement')
sys.stdout.buffer.write(z)
