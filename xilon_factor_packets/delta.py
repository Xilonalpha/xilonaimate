"""Pack only certificates not already present in an independently checked base."""
import argparse, json, lzma
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--base',action='append',required=True,type=Path)
p.add_argument('--out',required=True,type=Path)
p.add_argument('inputs',nargs='+',type=Path)
args=p.parse_args()
known=set()
for path in args.base:
    with (lzma.open(path,'rt') if str(path).endswith('.xz') else path.open()) as f:
        known.update(tuple(r['parents']) for r in map(json.loads,f) if r['status']=='closed')
add={}
for path in args.inputs:
    parts=path.read_text().splitlines()
    for i,line in enumerate(parts):
        try:r=json.loads(line)
        except json.JSONDecodeError:
            if i+1==len(parts): break
            raise
        if r['status']!='closed':continue
        k=tuple(r['parents'])
        if k not in known and (k not in add or r['nodes']<add[k]['nodes']):
            add[k]=r
with args.out.open('w') as f:
    for k in sorted(add,key=lambda a:(len(a),a)):
        f.write(json.dumps(add[k],separators=(',',':'))+'\n')
