"""Pair a head-producer stream with its public, fixed graph list."""
import gzip
import json
from pathlib import Path
from sorted_rises import jobs
from layer import inputs
a=inputs()
a.add_argument('--length',type=int)
a.add_argument('--output',type=Path,required=True)
a.add_argument('--stream',type=Path,required=True)
p=a.parse_args()
lines=list(p.stream.open())
J=list(jobs(p))
if len(lines)>len(J):
    raise ValueError('producer returned unexpected inventory')
raw=[]
for (i,_,_,_,k,_),line in zip(J,lines):
    x=json.loads(line)
    x['id']=i;x['prefix']=k
    raw.append(json.dumps(x,separators=(',',':'))+'\n')
p.output.write_bytes(gzip.compress(''.join(raw).encode(),compresslevel=9,mtime=0))
