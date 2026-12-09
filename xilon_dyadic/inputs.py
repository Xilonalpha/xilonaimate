import csv,json,sys,zipfile
from pathlib import Path
from rational import verify

def inputs(zip_path, keep=None):
    with zipfile.ZipFile(zip_path) as z:
        old=json.loads(z.read('xilon_extendcarry/ledger.json'))
        rows=list(csv.DictReader(z.read('xilon_extendcarry/registru.csv').decode().splitlines()))
    known=set(old['excluded_ids'])
    for row in rows:
        index=int(row['index'])
        if row['id'] in known or (keep is not None and index not in keep):continue
        raw,b=row['id'].rsplit(':',1)
        E=json.loads(raw);b=int(b)+1
        H=[];verify(E,{b,11},H)
        H.extend([0]*(11-len(H)))
        yield (index,b,*[v for e in E for v in e],*H),row,old

if __name__=='__main__':
    keep={int(x.split()[0]) for x in Path(sys.argv[2]).read_text().splitlines()} if len(sys.argv)>2 else None
    for data,_,_ in inputs(sys.argv[1],keep): print(*data)
