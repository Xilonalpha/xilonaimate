import argparse,json
from pathlib import Path
p=argparse.ArgumentParser(description='Assemble ordered proof stages from prefix or box records.')
p.add_argument('inputs',nargs='+',help='transfer:FILE or boxed:FILE in dependency order')
a=p.parse_args()
for text in a.inputs:
    kind,path=text.split(':',1)
    if kind not in {'transfer','boxed'}:raise ValueError(kind)
    parts=Path(path).read_text().splitlines()
    for i,line in enumerate(parts):
        try:row=json.loads(line)
        except json.JSONDecodeError:
            if i+1==len(parts):break
            raise
        if kind=='boxed' and row.get('status')!='closed':continue
        print(json.dumps(dict(kind=kind,certificate=row),separators=(',',':')))
