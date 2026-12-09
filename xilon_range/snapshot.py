"""Combine independent, unexhausted replay results, then reconcile the canonical ledger."""
import argparse
import csv
import json
from pathlib import Path

def ids(files):
    got = set()
    for f in files:
        for line in f.read_text().splitlines():
            cols = line.split()
            if len(cols) == 4 and cols[1:] and cols[1] == '1' and cols[3] == '0':
                got.add(int(cols[0]))
    return got

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scans', type=Path)
    parser.add_argument('base',type=Path)
    parser.add_argument('destination',type=Path)
    parser.add_argument('--at-least',type=int,default=5000)
    parser.add_argument('--limit',type=int)
    args = parser.parse_args()
    yes = ids(args.scans.glob('i-*.fast')) & ids((args.scans/'check').glob('*.out'))
    shortlist = sorted(yes)[:args.limit]
    assert len(shortlist) >= args.at_least, (len(shortlist),args.at_least)
    selected=set(shortlist)
    ledger=json.loads((args.base/'ledger.json').read_text())
    known,conditional=set(ledger['excluded_ids']),set(ledger['conditional_only_ids'])
    chosen,seen,formal,mixed=set(),set(),[],{}
    with (args.base/'registru.csv').open() as f:
        for row in csv.DictReader(f):
            i=int(row['index'])
            assert i not in seen;seen.add(i)
            if i not in selected:continue
            key=row['id']
            assert key not in known|chosen and row['statut']!='EXCLUS'
            E=json.loads(key.rsplit(':',1)[0])
            assert len(E)==11 and all(max(e)==j for j,e in enumerate(E))
            m=str(sum(a!=b for a,b in E));mixed[m]=mixed.get(m,0)+1
            formal.append(int(row['pondere_formala']));chosen.add(key)
    assert len(seen)==30639 and len(chosen)==len(selected)
    result=dict(inventory=30639,new_excluded=len(chosen),
        total_excluded=len(known|chosen),remaining=30639-len(known|chosen),
        conditional_only=len(conditional-chosen),by_mixed=dict(sorted(mixed.items())),
        formal_weight_min=min(formal),formal_weight_max=max(formal))
    args.destination.mkdir(parents=True,exist_ok=True)
    (args.destination/'manifest.json').write_text(json.dumps(shortlist,separators=(',',':'))+'\n')
    (args.destination/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
