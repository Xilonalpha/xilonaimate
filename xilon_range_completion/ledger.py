"""Reproduce the completion of the full-range chronological replay from the first ledger."""
import argparse
import csv
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent / 'xilon_chronological'
MODES = (('recheck', '6', '62000'), ('verify', '6', '160000'))

def replay(mode, data, target):
    binary, cutoff, limit = mode
    results = subprocess.check_output(
        [str(TOOLS / binary), cutoff, limit, str(target)], input=data, text=True)
    records = {}
    for line in results.splitlines():
        ident, excluded, count, unknown = map(int, line.split())
        assert ident not in records
        records[ident] = (excluded, unknown)
    return records

def reread(rows):
    data = ''.join(' '.join(map(str, row)) + '\n' for row in rows)
    expected = {r[0]: (1, 0) for r in rows}
    return all(replay(mode, data, 513) == expected for mode in MODES)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('--jobs', type=int, default=8)
    args = parser.parse_args()
    base = json.loads((args.base / 'ledger.json').read_text())
    known, conditional = set(base['excluded_ids']), set(base['conditional_only_ids'])
    manifest = json.loads((HERE / 'manifest.json').read_text())
    assert len(known) == 19595 and base['remaining'] == 11044
    assert len(manifest) == len(set(manifest)) > 0
    selected = set(manifest)
    rows, cert, mixed, seen, formal = [], set(), {}, set(), []
    with (args.base / 'registru.csv').open(newline='') as f:
        for record in csv.DictReader(f):
            i = int(record['index'])
            assert i not in seen
            seen.add(i)
            if i not in selected:
                continue
            assert record['id'] not in known | cert
            E,b = record['id'].rsplit(':',1)
            E = json.loads(E)
            assert len(E) == 11 and all(max(e)==j for j,e in enumerate(E))
            rows.append([i,int(b)+1,*(v for e in E for v in e),*[2048]*11])
            cert.add(record['id'])
            m = str(sum(p!=q for p,q in E))
            mixed[m] = mixed.get(m, 0)+1
            formal.append(int(record['pondere_formala']))
    assert len(seen)==30639 and len(rows)==len(selected)
    control = (TOOLS/'control.in').read_text()
    assert all(replay(mode, control, 512) == {30353: (0,0)} for mode in MODES)
    batches = [rows[j:j+16] for j in range(0,len(rows),16)]
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        assert all(pool.map(reread, batches))
    summary = dict(inventory=30639, new_excluded=len(cert),
                   total_excluded=len(known|cert), remaining=30639-len(known|cert),
                   conditional_only=len(conditional-cert),
                   by_mixed=dict(sorted(mixed.items())),
                   formal_weight_min=min(formal),formal_weight_max=max(formal))
    assert summary == json.loads((HERE/'summary.json').read_text())
    base.update(previous_excluded=len(known),new_excluded=len(cert),
                cumulative_excluded=summary['total_excluded'],remaining=summary['remaining'],
                conditional_extra=len(conditional-cert),remaining_if_clift_eight=30639-len(known|cert|conditional),
                two_mixed_remaining=base['two_mixed_remaining']-mixed.get('2',0),
                excluded_ids=sorted(known|cert),conditional_only_ids=sorted(conditional-cert))
    (HERE/'ledger.json').write_text(json.dumps(base,indent=2)+'\n')
    with (args.base/'registru.csv').open(newline='') as f, (HERE/'registru.csv').open('w',newline='') as g:
        reader = csv.DictReader(f)
        writer = csv.DictWriter(g,reader.fieldnames)
        writer.writeheader()
        for row in reader:
            if row['id'] in cert:
                row.update(statut='EXCLUS',surse='chronological_range_cutoff_6_completion')
            writer.writerow(row)
    print(json.dumps(summary,indent=2))

if __name__ == '__main__':
    main()
