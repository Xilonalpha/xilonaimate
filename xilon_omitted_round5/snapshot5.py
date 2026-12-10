"""Keep only newline-terminated proof records from possibly running shards."""
import json,lzma,sys
from pathlib import Path
from scope5 import WORK
for s in map(Path,sys.argv[1:]):
    a=s.read_bytes()
    if not a:continue
    D=lzma.LZMADecompressor()
    a=D.decompress(a)
    a=a[:a.rfind(b'\n')+1]
    if not a:continue
    if any(json.loads(l)['status']!='closed' for l in a.splitlines()):raise ValueError(s)
    p=WORK/('snapshot-'+s.name)
    p.write_bytes(lzma.compress(a,preset=3))
    print(p,flush=True)
