"""Remove finished proof keys before running another exact replay."""
import argparse,json,lzma
from pathlib import Path
from scope16 import inputs,key
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('source',type=Path);a.add_argument('exclude',type=Path,nargs='*');o=a.parse_args()
    I,*_=inputs();E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    C=0;N=0
    with lzma.open(o.source,'rt') as f,lzma.open(o.out,'wt',preset=3) as w:
        for l in f:
            q=json.loads(l);k=key(q)
            if k in E:continue
            if k not in I or q['multiplicity']!=I[k]:raise ValueError('bad source scope')
            E.add(k);w.write(l);C+=I[k];N+=1
    print(dict(heads=N,configurations=C))
