"""Store only closed, disjoint terminal producer trees for independent replay."""
from collections import Counter
import json
import lzma
from pathlib import Path
import sys
from supplement import remaining, need

out=Path(sys.argv[1]);out.mkdir(exist_ok=True)
paths=[Path(p) for p in sys.argv[2:]]
scope=list(sorted(remaining().items()))
seen=set()
totals=Counter()
for k,p in enumerate(paths):
    with lzma.open(out/f'pack-{k:02}.xz','xt',preset=6) as z:
        for line in p.open():
            r=json.loads(line)
            t=r['rank'];need(type(t) is int and 0<=t<len(scope) and t not in seen,'bad or repeated rank')
            seen.add(t)
            i,(g,j)=scope[t]
            need(g==tuple(map(tuple,r['head'])) and j==r['first'],'producer topology mismatch')
            totals[r['status']]+=1
            if r['status']=='closed':
                r['id']=i
                z.write(json.dumps(r,separators=(',',':'))+'\n')
need(len(seen)==len(scope),'incomplete historical plan')
print(json.dumps(dict(totals),sort_keys=True))
