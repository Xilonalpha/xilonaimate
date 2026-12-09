import csv,json,sys
from multiprocessing import get_context
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_dyadic'))
from rational import verify

def form(row):
    i=int(row['index'])
    raw,b=row['id'].rsplit(':',1)
    E=json.loads(raw); b=int(b)+1
    H=[];verify(E,{b,len(E)},H)
    H.extend([0]*(len(E)-len(H)))
    return i,b,*[x for edge in E for x in edge],*H

def draw(table,candidates):
    keep={int(z.split()[0]) for z in Path(candidates).read_text().splitlines()}
    with open(table,newline='') as f:
        rows=[r for r in csv.DictReader(f) if int(r['index']) in keep]
    if len(rows)>=24:
        with get_context('fork').Pool(7) as pool:
            yield from pool.imap(form,rows,chunksize=8)
    else:
        yield from map(form,rows)
if __name__=='__main__':
    for x in draw(*sys.argv[1:]):print(*x)
