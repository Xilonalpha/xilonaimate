"""Keep only complete terminal families and the predecessor layers they use."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('inputs',nargs='+',type=Path)
opts=p.parse_args()
known={}
for f in opts.inputs:
    parts=f.read_text().splitlines()
    for i,line in enumerate(parts):
        try:a=json.loads(line)
        except json.JSONDecodeError:
            if i+1==len(parts):break
            raise
        if a['status']!='closed':continue
        k=tuple(a['parents'])
        if k not in known or a['nodes']<known[k]['nodes']:known[k]=a
keep=set()
def select(k):
    if k in keep:return
    data=known[k]
    if data.get('tail'):select(k[:-1])
    keep.add(k)
for k in known:
    if len(k)==11:select(k)
for k in sorted(keep,key=lambda x:(len(x),x)):
    print(json.dumps(known[k],sort_keys=True,separators=(',',':')))
