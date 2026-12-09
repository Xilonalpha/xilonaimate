"""Pack full boxed certificates in dependency order; use check.py afterwards."""
import argparse, json
from pathlib import Path
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('inputs',nargs='+',type=Path)
a.add_argument('--out',required=True,type=Path)
args=a.parse_args()
out={}
for path in args.inputs:
    parts=path.read_text().splitlines()
    for i,line in enumerate(parts):
        try:
            row=json.loads(line)
        except json.JSONDecodeError:
            if i+1==len(parts): break
            raise
        if row['status']!='closed': continue
        key=tuple(row['parents'])
        if key not in out or row['nodes']<out[key]['nodes']:
            out[key]=row
with args.out.open('w') as f:
    for key in sorted(out,key=lambda a:(len(a),a)):
        f.write(json.dumps(out[key],separators=(',',':'))+'\n')
