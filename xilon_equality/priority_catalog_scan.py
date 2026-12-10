"""Read and validate the shape of one original local catalogue, without unpacking."""
import collections
import gzip
import hashlib
from pathlib import Path
import sys


def scan(path: Path):
    opener = gzip.open if path.suffix==".gz" else open
    h = hashlib.sha256()
    counts=collections.Counter()
    records=[]
    with opener(path,"rb") as f:
        for i,line in enumerate(f,1):
            h.update(line)
            if i%3==1:
                assert line.startswith(b"// "), (path,i)
                rep=int(line[3:].strip())
            elif i%3==2:
                index,weight,dimension,form = line.split(maxsplit=3)
                assert index.isdigit() and weight.isdigit() and dimension.isdigit()
                assert b"@(" in form, (path,i)
                counts[int(weight)]+=1
                if rep in {575,2619,589375,618005069375,39093748429775}:
                    records.append((rep,int(index),int(weight)))
        assert i==3*sum(counts.values())
    if path.suffix==".gz":
        expected=int(path.name.split("_b",1)[1].split(".",1)[0])
        assert set(counts)=={expected}
    print(path.name,sum(counts.values()),h.hexdigest(),sorted(counts.items()))
    if records:
        print("explicit representative rows:",records)


if __name__=="__main__":
    for arg in sys.argv[1:]:
        scan(Path(arg))
