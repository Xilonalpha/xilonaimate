"""Rebuild the reduced-graph ledger and optionally replay all certifications."""
import csv,json,sys,subprocess
from collections import Counter, defaultdict
from pathlib import Path
from replay_input import draw

base=Path(sys.argv[1])
previous=json.loads((base/'ledger.json').read_text())
assert previous['remaining']==20269 and previous['cumulative_excluded']==10370
manifest={}
for line in Path('verified.tsv').read_text().splitlines():
    i,k,mode=line.split()
    assert int(i) not in manifest and mode in ('basic','masks','symbolic','all','dynamic')
    manifest[int(i)]=int(k),mode
if '--regenerate-only' not in sys.argv:
    by_mode=defaultdict(set)
    for i, method in manifest.items():by_mode[method].add(i)
    for (k,mode),ids in sorted(by_mode.items()):
        use=Path('replay_filter.txt');use.write_text(''.join(f'{i}\n' for i in sorted(ids)))
        data=''.join(' '.join(map(str,row))+'\n' for row in draw(base/'registru.csv',use))
        cmd=['./replay',str(k)] if mode=='basic' else ['./replay_extra',str(k),mode]
        p=subprocess.run(cmd,input=data,capture_output=True,text=True,check=True)
        passed={int(r.split()[0]) for r in p.stdout.splitlines() if r.split()[1]=='1'}
        assert passed==ids,(mode,k,ids-passed,passed-ids)
    Path('replay_filter.txt').unlink(missing_ok=True)
stock=csv.DictReader((base/'registru.csv').open())
known=set(previous['excluded_ids']);cond=set(previous['conditional_only_ids'])
extra=set();stat=Counter()
with Path('registru.csv').open('w',newline='') as f:
    w=csv.DictWriter(f,stock.fieldnames);w.writeheader()
    for r in stock:
        i=int(r['index'])
        if i in manifest:
            s=r['id'];assert s not in known|extra
            E=json.loads(s.rsplit(':',1)[0])
            stat[sum(p!=q for p,q in E)]+=1
            r['statut']='EXCLUS'
            r['surse']='exponent_collisions_'+manifest[i][1]
            extra.add(s)
        w.writerow(r)
assert len(extra)==len(manifest)
d=previous.copy()
d.update(previous_excluded=len(known),new_excluded=len(extra),cumulative_excluded=len(known|extra),
    remaining=previous['inventory']-len(known|extra),conditional_extra=len(cond-extra),
    remaining_if_clift_eight=previous['inventory']-len(known|extra|cond),
    two_mixed_remaining=previous['two_mixed_remaining']-stat[2],
    excluded_ids=sorted(known|extra),conditional_only_ids=sorted(cond-extra))
Path('ledger.json').write_text(json.dumps(d,indent=2)+'\n')
out={k:d[k] for k in ('inventory','new_excluded','cumulative_excluded','remaining',
    'conditional_extra','remaining_if_clift_eight','two_mixed_remaining')}
out['by_mixed']=dict(stat); out['by_mode']=dict(Counter(mode for _,mode in manifest.values()))
Path('summary.json').write_text(json.dumps(out,indent=2)+'\n')
print(out)
