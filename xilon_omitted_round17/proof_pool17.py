"""Lossless content-addressed transport for exact nested replay archives."""
import argparse,hashlib,json,lzma
from pathlib import Path

def serialize(x):return json.dumps(x,separators=(',',':'),ensure_ascii=True).encode()
def digest(x):return hashlib.sha256(x).hexdigest()

def compact(source,dest):
    tab={};roots=[]
    def pack(q,depth=0):
        if depth>20:raise ValueError('proof too deep')
        if 'children' in q:
            q=dict(q);q['children']=[pack(u,depth+1) for u in q['children']]
        data=serialize(q);h=digest(data)
        if tab.setdefault(h,data)!=data:raise ValueError('proof identifier collision')
        return h
    with lzma.open(source,'rb') as f:
        for l in f:roots.append(pack(json.loads(l)))
    with lzma.open(dest,'wb',preset=5) as f:
        f.write(serialize(dict(schema='xilon.proof-pool.v1',roots=roots))+b'\n')
        for h,a in sorted(tab.items()):f.write(h.encode()+b' '+a+b'\n')
    print(dict(roots=len(roots),unique_objects=len(tab)))

def expand(source,dest):
    tab={};seen=set()
    with lzma.open(source,'rb') as f:
        h=json.loads(next(f))
        if h.get('schema')!='xilon.proof-pool.v1' or not isinstance(h.get('roots'),list):raise ValueError('wrong proof pool')
        for l in f:
            k,b=l.rstrip(b'\n').split(b' ',1);k=k.decode('ascii')
            if k in tab or k!=digest(b):raise ValueError('wrong proof pool object')
            tab[k]=b
    def unpack(k,path):
        if k not in tab or k in path or len(path)>20:raise ValueError('missing or cyclic proof object')
        q=json.loads(tab[k]);seen.add(k)
        if 'children' in q:q['children']=[unpack(s,(*path,k)) for s in q['children']]
        return q
    with lzma.open(dest,'wb',preset=4) as f:
        for k in h['roots']:f.write(serialize(unpack(k,()))+b'\n')
    if seen!=tab.keys():raise ValueError('proof pool contains unused objects')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('mode',choices=('compact','expand'))
    a.add_argument('source',type=Path);a.add_argument('dest',type=Path);o=a.parse_args()
    (compact if o.mode=='compact' else expand)(o.source,o.dest)
