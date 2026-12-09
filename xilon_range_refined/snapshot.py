"""Snapshot tested results, intersect by replay mode, and reconcile with the preceding ledger."""
import argparse
import csv
import json
from collections import Counter
from pathlib import Path

def read(files):
    out=set()
    for f in files:
        if not f.exists():continue
        for line in f.read_text().splitlines():
            p=line.split()
            if len(p)==4 and p[1]=='1' and p[3]=='0':out.add(int(p[0]))
    return out

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder',type=Path)
    parser.add_argument('base',type=Path)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--at-least',type=int,default=2000)
    args=parser.parse_args()
    p=args.folder
    m={}
    def add(mode,src,checks):
        for i in read(src)&read(checks):m.setdefault(i,mode)
    add('plain8',p.glob('*.08'),[p/'plain_check8.out'])
    add('geometry7',p.glob('*.g'),p.glob('c7-*.checked'))
    add('geometry8',p.glob('*.g8'),p.glob('c8-*.checked'))
    add('tail9',p.glob('*.tail'),p.glob('c9-*.checked'))
    add('geometry8wide',p.glob('*.g8'),[p/'c8.extra.checked'])
    add('tail9wide',p.glob('*.tail'),[p/'c9.extra.checked'])
    add('wide11',p.glob('*.wide'),[p/'c11.extra.checked'])
    add('window8',p.glob('*.window'),[*p.glob('wc-*.out'),*p.glob('z-*.verified')])
    assert len(m)>=args.at_least,(len(m),args.at_least)
    old=json.loads((args.base/'ledger.json').read_text())
    known=set(old['excluded_ids']);cond=set(old['conditional_only_ids'])
    seen=set();new=set();latest=0;weights=[];mixed=Counter()
    for row in csv.DictReader((args.base/'registru.csv').open()):
        i=int(row['index'])
        assert i not in seen
        seen.add(i)
        if i not in m:continue
        key=row['id'];assert key not in known and key not in new
        E=json.loads(key.rsplit(':',1)[0])
        latest+=all(max(e)==j for j,e in enumerate(E))
        mixed[str(sum(a!=b for a,b in E))]+=1
        weights.append(int(row['pondere_formala']))
        new.add(key)
    assert len(seen)==30639 and len(new)==len(m)
    result=dict(inventory=30639,new_excluded=len(new),total_excluded=len(known|new),
        remaining=30639-len(known|new),conditional_only=len(cond-new),
        by_mixed=dict(sorted(mixed.items())),formal_weight_min=min(weights),formal_weight_max=max(weights),
        latest_operand_excluded=latest,other_excluded=len(new)-latest,by_mode=dict(sorted(Counter(m.values()).items())))
    args.dest.mkdir(parents=True,exist_ok=True)
    (args.dest/'manifest.json').write_text(json.dumps(sorted(m.items()),separators=(',',':'))+'\n')
    (args.dest/'summary.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
