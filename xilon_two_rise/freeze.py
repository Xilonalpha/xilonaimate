"""Pack only complete independent candidate trees; their existence is not a verdict."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('inputs',nargs='+',type=Path)
opts=p.parse_args()
out={}
for path in opts.inputs:
    parts=path.read_text().splitlines()
    for i,line in enumerate(parts):
        try:row=json.loads(line)
        except json.JSONDecodeError:
            if i+1==len(parts):break
            raise
        if row.get('status')!='closed':continue
        k=row['id']
        if k not in out or row['nodes']<out[k]['nodes']:out[k]=row
for k in sorted(out):print(json.dumps(out[k],sort_keys=True,separators=(',',':')))
