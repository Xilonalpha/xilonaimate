"""Generate exact complete GMP proofs for unresolved sorted terminal slices."""
import argparse
import json
from pathlib import Path
import subprocess
from collections import Counter
from reuse import source,exposed
from layer import inputs,unpack

a=inputs()
a.add_argument('--binary',type=Path,required=True)
a.add_argument('--nodes',type=int,default=3000000)
a.add_argument('--length',type=int,default=11)
a.add_argument('--shard',type=int,default=0)
a.add_argument('--shards',type=int,default=1)
p=a.parse_args()
left={tuple(x['address']) for x in unpack(p.archive) if exposed(x['tree'])}
for wi,(key,g,j,R,seed,start) in enumerate(q for q in source(p) if q[0] in left):
    if wi%p.shards!=p.shard:continue
    D=' '.join(map(str,(len(g),j,start,*[a for a,b in g],*[b for a,b in g],len(R),*(v for c,b in R for v in (*c,b)))))+'\n'
    q=subprocess.run([str(p.binary),str(p.nodes)],input=D,capture_output=True,text=True,check=True)
    obj=json.loads(q.stdout)
    obj['address']=key
    print(json.dumps(obj,separators=(',',':')),flush=True)
