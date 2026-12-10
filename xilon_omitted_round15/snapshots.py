"""Read only complete JSONL records even while a producer is writing."""
import argparse,json,lzma
from pathlib import Path
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('output',type=Path);a.add_argument('sources',nargs='+',type=Path)
    p=a.parse_args();N=0
    with lzma.open(p.output,'wb',preset=3) as f:
        for path in p.sources:
            b=path.read_bytes()
            if path.suffix=='.xz' and b:
                b=lzma.LZMADecompressor().decompress(b)
            for l in b[:b.rfind(b'\n')+1].splitlines():
                if json.loads(l).get('status')=='closed':f.write(l+b'\n');N+=1
    print(N)
