"""Group the omitted f=11 audit frontier by exact second-rise prefix."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from pathlib import Path


def summarize(path, receipt):
    h=hashlib.sha256()
    members=Counter()
    for line in path.open('rb'):
        h.update(line)
        g,J=json.loads(line)
        if len(g)!=11 or len(J)!=2 or not (2<=J[0]<J[1]<=11):
            raise ValueError('bad scope')
        j,r=J
        key=tuple(map(tuple,g[:r])),j,r
        members[key]+=1
    if h.hexdigest()!=receipt['omitted_open_sha256']:
        raise ValueError('manifest does not match replayed inventory')
    cases=Counter()
    families=Counter()
    early=0
    best=None
    for (g,j,r),n in sorted(members.items()):
        col=f'{j},{r}'
        cases[col]+=n
        families[col]+=1
        if r<11:
            early+=1
        if best is None or n>best['covers']:
            best=dict(head=g,rises=[j,r],covers=n,target=1<<(r-2))
    if dict(cases)!=receipt['omitted_open_by_rises']:
        raise ValueError('manifest counts do not match')
    return dict(schema='xilon.second-rise-families.v1',manifest_sha256=h.hexdigest(),
                candidates=sum(cases.values()),families=len(members),
                early_families=early,largest_family=best,
                by_rises={col:dict(cases=count,families=families[col])
                          for col,count in cases.items()})


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path)
    p.add_argument('receipt',type=Path)
    a=p.parse_args()
    print(json.dumps(summarize(a.manifest,json.loads(a.receipt.read_text())),
                     indent=2,sort_keys=True))
