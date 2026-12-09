"""List restricted-inventory graphs covered by the star transfer lemma.

This classifier does not apply or validate any external theorem, or
change the ledger. It reports the conditional scope of the bridge.
"""
import argparse
import csv
import json
from pathlib import Path


def classify(path):
    seen=set()
    star=[]
    other=[]
    for row in csv.DictReader(Path(path).open(newline='')):
        ident=row['id'];i=int(row['index'])
        if ident in seen:
            raise ValueError(f'duplicate graph {i}')
        seen.add(ident)
        if row['statut']=='EXCLUS':
            continue
        if row['statut'] not in ('NEELIMINAT','EXCLUS_CU_CLIFT'):
            raise ValueError(f'unexpected status {row["statut"]}')
        raw,tag=ident.rsplit(':',1)
        E=json.loads(raw); rises={int(tag)+1,len(E)}
        if len(E)!=11 or len(rises)!=2 or not all(1<=r<=len(E) for r in rises):
            raise ValueError(f'not an 11-operation, two-rise graph: {i}')
        if any(len(edge)!=2 or not all(type(a) is int and 0<=a<j for a in edge)
               for j,edge in enumerate(E,1)):
            raise ValueError(f'invalid ordered DAG {i}')
        (star if all(j-1 in edge for j,edge in enumerate(E,1)) else other).append(i)
    return dict(inventory=len(seen),star_indices=sorted(star),other_indices=sorted(other),
                star=len(star),other=len(other),open=len(star)+len(other))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv',type=Path)
    parser.add_argument('--ids',action='store_true')
    args=parser.parse_args()
    out=classify(args.csv)
    if not args.ids:out={k:v for k,v in out.items() if not k.endswith('_indices')}
    print(json.dumps(out,indent=2))


if __name__=='__main__':
    main()
