"""Reproduce the certified geometric cuts and update the reduced-graph ledger."""
import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'xilon_chronological'
MODES={
    'plain8': ((OLD/'recheck',8,250000),(OLD/'verify',8,500000)),
    'geometry7': ((HERE/'geometry',7,150000),(HERE/'regeometry',7,500000)),
    'geometry8': ((HERE/'geometry',8,260000),(HERE/'regeometry',8,500000)),
    'tail9': ((HERE/'tail_geometry',9,250000),(HERE/'regeometry',9,500000)),
    'geometry8wide': ((HERE/'geometry',8,260000),(HERE/'wide_regeometry',8,600000)),
    'tail9wide': ((HERE/'tail_geometry',9,250000),(HERE/'wide_regeometry',9,600000)),
    'wide11': ((HERE/'wide_geometry',11,450000),(HERE/'wide_regeometry',11,600000)),
    'window8': ((HERE/'window_geometry',8,250000),(HERE/'window_regeometry',8,500000)),
}

def call(mode,data,target=513):
    exe,cut,budget=mode
    buf=subprocess.check_output([str(exe),str(cut),str(budget),str(target)],input=data,text=True)
    parsed={}
    for line in buf.splitlines():
        i,e,_,u=map(int,line.split())
        assert i not in parsed
        parsed[i]=(e,u)
    return parsed

def confirm(job):
    mode,rows=job
    data=''.join(' '.join(map(str,row))+'\n' for row in rows)
    need={row[0]:(1,0) for row in rows}
    return all(call(setting,data)==need for setting in MODES[mode])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base',type=Path)
    parser.add_argument('--jobs',type=int,default=8)
    args=parser.parse_args()
    base=json.loads((args.base/'ledger.json').read_text())
    known,conditional=set(base['excluded_ids']),set(base['conditional_only_ids'])
    assert len(known)==25669 and base['remaining']==4970
    pairs=json.loads((HERE/'manifest.json').read_text())
    mode_by_id={i:m for i,m in pairs}
    assert len(mode_by_id)==len(pairs)>0 and set(mode_by_id.values())<=MODES.keys()
    good=set();seen=set();mixed={};weights=[];batches={}
    stars=0
    with (args.base/'registru.csv').open(newline='') as f:
        for record in csv.DictReader(f):
            i=int(record['index'])
            assert i not in seen;seen.add(i)
            if i not in mode_by_id:continue
            ident=record['id'];assert ident not in known and ident not in good
            E,b=ident.rsplit(':',1);E=json.loads(E)
            assert len(E)==11 and all(0<=min(e)<=max(e)<=j for j,e in enumerate(E))
            stars+=all(max(e)==j for j,e in enumerate(E))
            m=str(sum(a!=b for a,b in E));mixed[m]=mixed.get(m,0)+1
            weights.append(int(record['pondere_formala']))
            good.add(ident)
            batches.setdefault(mode_by_id[i],[]).append([i,int(b)+1,*(v for e in E for v in e),*[2048]*11])
    assert len(seen)==30639 and len(good)==len(mode_by_id)
    control=(OLD/'control.in').read_text()
    assert all(call(setting,control,512)=={30353:(0,0)} for m in batches for setting in MODES[m])
    jobs=[(m,rows[j:j+12]) for m,rows in batches.items() for j in range(0,len(rows),12)]
    with ThreadPoolExecutor(max_workers=args.jobs) as executor:
        assert all(executor.map(confirm,jobs))
    summary=dict(inventory=30639,new_excluded=len(good),
        total_excluded=len(known|good),remaining=30639-len(known|good),
        conditional_only=len(conditional-good),by_mixed=dict(sorted(mixed.items())),
        formal_weight_min=min(weights),formal_weight_max=max(weights),
        latest_operand_excluded=stars, other_excluded=len(good)-stars,
        by_mode={m:len(batches[m]) for m in sorted(batches)})
    assert summary==json.loads((HERE/'summary.json').read_text())
    base.update(previous_excluded=len(known),new_excluded=len(good),
        cumulative_excluded=summary['total_excluded'],remaining=summary['remaining'],
        conditional_extra=len(conditional-good),remaining_if_clift_eight=30639-len(known|good|conditional),
        two_mixed_remaining=base['two_mixed_remaining']-mixed.get('2',0),
        excluded_ids=sorted(known|good),conditional_only_ids=sorted(conditional-good))
    (HERE/'ledger.json').write_text(json.dumps(base,indent=2)+'\n')
    with (args.base/'registru.csv').open(newline='') as f, (HERE/'registru.csv').open('w',newline='') as g:
        reader=csv.DictReader(f);writer=csv.DictWriter(g,reader.fieldnames);writer.writeheader()
        for row in reader:
            i=int(row['index'])
            if i in mode_by_id:row.update(statut='EXCLUS',surse='geometric_'+mode_by_id[i])
            writer.writerow(row)
    print(json.dumps(summary,indent=2))

if __name__=='__main__':
    main()
