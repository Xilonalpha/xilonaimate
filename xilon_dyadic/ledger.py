"""Reproduce the 16 certifications with exact prefix caps and two grid engines."""
import csv,hashlib, io,json,subprocess,sys,zipfile
from collections import Counter
from pathlib import Path
from inputs import inputs

base=Path(sys.argv[1])
expected='310b4c6bba730daf02a8bde9f72f68791ead9bb748fcca335781de99aaaebcbf'
assert hashlib.sha256(base.read_bytes()).hexdigest()==expected
candidates={int(line) for line in Path('candidates').read_text().splitlines()}
rows=list(inputs(base, candidates))
assert rows and rows[0][2]['remaining']==20285
selected=[(data,row) for data,row,old in rows if data[0] in candidates]
old=rows[0][2]
assert len(selected)==len(candidates)
feed=''.join(' '.join(map(str,row))+'\n' for row,_ in selected)
def run(cmd):
    p=subprocess.run(cmd,input=feed,text=True,capture_output=True,check=True)
    return dict(tuple(map(int,line.split())) for line in p.stdout.splitlines())
a=run(['./scan','10'])
b=run(['./verify','10'])
assert a==b and set(a)==candidates
records=[];ids=set()
old_ids=set(old['excluded_ids']);cond=set(old['conditional_only_ids'])
for inp,row in selected:
    id=row['id']; i=inp[0]
    assert id not in old_ids|ids and b[i]<=512
    G=json.loads(id.rsplit(':',1)[0])
    records.append(dict(index=i,id=id,upper=b[i],mixed=sum(p!=q for p,q in G),formerly_conditional=id in cond))
    ids.add(id)
counts=Counter(rec['mixed'] for rec in records)
new=dict(old)
new.update(previous_excluded=len(old_ids),new_excluded=len(ids),cumulative_excluded=len(old_ids|ids),
    remaining=old['inventory']-len(old_ids|ids), conditional_extra=len(cond-ids),
    remaining_if_clift_eight=old['inventory']-len(old_ids|ids|cond),
    excluded_ids=sorted(old_ids|ids),conditional_only_ids=sorted(cond-ids),
    two_mixed_remaining=old['two_mixed_remaining']-counts[2],base_sha256=expected)
Path('ledger.json').write_text(json.dumps(new,indent=2)+'\n')
with zipfile.ZipFile(base) as z:
    stock=csv.DictReader(io.StringIO(z.read('xilon_extendcarry/registru.csv').decode()))
    with Path('registru.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,stock.fieldnames)
        writer.writeheader()
        for row in stock:
            if row['id'] in ids:
                row['statut']='EXCLUS'
                row['surse']='dyadic_window'
            writer.writerow(row)
Path('results.json').write_text(json.dumps(dict(baseline_sha256=expected,window=10,by_mixed=counts,new=records),indent=2)+'\n')
print({k:v for k,v in new.items() if not isinstance(v,(list,dict))})
print('New by mixed count:',counts, 'formerly conditional:',len(cond&ids))
