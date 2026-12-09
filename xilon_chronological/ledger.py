"""Reproduce the two independent branch checks and the checkpoint ledger."""
import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

P = Path(__file__).resolve().parent

def run(binary, data, target=513):
    raw = subprocess.check_output([str(P / binary), '7', '110000', str(target)],
                                  input=data, text=True)
    return {int(i): (int(excluded), int(unknown))
            for i, excluded, _, unknown in map(str.split, raw.splitlines())}

def verify_batch(rows):
    data = ''.join(' '.join(map(str, row)) + '\n' for row in rows)
    ids = {row[0] for row in rows}
    return all(run(binary, data) == dict.fromkeys(ids, (1, 0))
               for binary in ('verify', 'recheck'))

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('--jobs', type=int, default=8)
    args = parser.parse_args()
    base = json.loads((args.base / 'ledger.json').read_text())
    known, conditional = set(base['excluded_ids']), set(base['conditional_only_ids'])
    manifest = json.loads((P / 'manifest.json').read_text())
    assert len(known) == 11588 and base['remaining'] == 19051
    assert len(manifest) == len(set(manifest)) and len(manifest) >= 2000
    selected = set(manifest)
    rows, cert, mixed, seen = [], set(), {}, set()
    with (args.base / 'registru.csv').open(newline='') as f:
        reader = csv.DictReader(f)
        for r in reader:
            i = int(r['index'])
            assert i not in seen
            seen.add(i)
            if i not in selected:
                continue
            assert r['id'] not in known | cert
            assert int(r['pondere_formala']) <= 576
            E,b = r['id'].rsplit(':',1)
            E = json.loads(E)
            assert len(E) == 11 and all(max(e)==j for j,e in enumerate(E))
            rows.append([i,int(b)+1,*(v for e in E for v in e),*[2048]*11])
            cert.add(r['id'])
            m = str(sum(p!=q for p,q in E))
            mixed[m] = mixed.get(m, 0)+1
    assert len(seen)==30639 and len(rows)==len(selected)
    control = (P/'control.in').read_text()
    assert all(run(binary, control, 512) == {30353: (0,0)}
               for binary in ('verify','recheck'))
    batches = [rows[j:j+16] for j in range(0,len(rows),16)]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        assert all(pool.map(verify_batch,batches))
    summary = dict(inventory=30639, new_excluded=len(cert),
                   total_excluded=len(known|cert), remaining=30639-len(known|cert),
                   conditional_only=len(conditional-cert),
                   by_mixed=dict(sorted(mixed.items())))
    assert summary == json.loads((P/'summary.json').read_text())
    base.update(previous_excluded=len(known),new_excluded=len(cert),
                cumulative_excluded=summary['total_excluded'],remaining=summary['remaining'],
                conditional_extra=len(conditional-cert),remaining_if_clift_eight=30639-len(known|cert|conditional),
                two_mixed_remaining=base['two_mixed_remaining']-mixed.get('2',0),
                excluded_ids=sorted(known|cert),conditional_only_ids=sorted(conditional-cert))
    (P/'ledger.json').write_text(json.dumps(base,indent=2)+'\n')
    with (args.base/'registru.csv').open(newline='') as f, (P/'registru.csv').open('w',newline='') as g:
        reader = csv.DictReader(f); writer = csv.DictWriter(g,reader.fieldnames)
        writer.writeheader()
        for row in reader:
            if row['id'] in cert:
                row.update(statut='EXCLUS',surse='chronological_symbolic_gaps')
            writer.writerow(row)
    print(json.dumps(summary,indent=2))

if __name__ == '__main__':
    main()
