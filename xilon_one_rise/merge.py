"""Combine complete trees from partial runs, then replay the resulting file."""
import argparse, json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('inputs',nargs='+',type=Path)
p.add_argument('--out',required=True,type=Path)
args=p.parse_args()
out={}
for path in args.inputs:
    rows=path.read_text().splitlines()
    for i,line in enumerate(rows):
        try:
            row=json.loads(line)
        except json.JSONDecodeError:
            if i+1==len(rows):
                break
            raise
        if row['status']!='closed':
            continue
        row.setdefault('diophantine',path.stem!='sorted')
        key=tuple(row['parents'])
        if key not in out or row['count']<out[key]['count']:
            out[key]=row
with args.out.open('w') as f:
    for key in sorted(out,key=lambda a:(len(a),a)):
        f.write(json.dumps(out[key],separators=(',',':'))+'\n')
