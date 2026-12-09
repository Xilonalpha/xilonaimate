"""Generate full scan inputs from a preceding distinct, complete registry."""
import argparse
import csv
import json
from pathlib import Path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('registry', type=Path)
    parser.add_argument('--passed', type=Path, help='Restrict to exclusions from first scanner output')
    args = parser.parse_args()
    passed=None
    if args.passed:
        passed=set()
        for row in args.passed.read_text().splitlines():
            i,excluded,_,unknown=map(int,row.split())
            if excluded and not unknown:
                passed.add(i)
    seen=set()
    with args.registry.open(newline='') as f:
        for record in csv.DictReader(f):
            i=int(record['index'])
            assert i not in seen; seen.add(i)
            if record['statut']=='EXCLUS' or (passed is not None and i not in passed):
                continue
            raw,rise=record['id'].rsplit(':',1)
            E=json.loads(raw)
            if len(E)==11 and all(max(edge)==j for j,edge in enumerate(E)):
                print(i,int(rise)+1,*(v for edge in E for v in edge),*[2048]*11)
    assert len(seen)==30639

if __name__=='__main__':
    main()
