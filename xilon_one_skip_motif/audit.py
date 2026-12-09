"""Audit an order obstruction outside the historical register; no ledger writes."""
import argparse
import csv
import gzip
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'xilon_inventory_audit'))
from verify import generate, generate_forward


def first_obstruction(g):
    # Previous step is pure latest-parent. The skipped sum has at most
    # one operand from that previous source block.
    for i, (p, q) in enumerate(g[1:], 1):
        if g[i - 1] == (i - 1, i - 1) and p < i and q < i - 1:
            return i
    return None


def independent_obstruction(g):
    for i in range(1, len(g)):
        # In units of A and P as ordered symbols (0 < A <= P),
        # encode strict upper bounds by an extra integer tie breaker.
        # The previous pure step is >= P+A, represented as (1,1,0).
        if g[i - 1][0] != i - 1 or g[i - 1][1] != i - 1:
            continue
        if any(t >= i for t in g[i]):
            continue
        bounds = [(1, 0, 0) if t == i - 1 else (0, 1, -1) for t in g[i]]
        p, a, strict = (sum(x) for x in zip(*bounds))
        # Substitute P=A+E with E>=0. Prove sum <= P+A
        # componentwise and strict because at least one old operand.
        if p <= 1 and p + a <= 2 and strict < 0:
            return i
    return None


def dominance(g):
    """Later operation's major block no newer; its minor block strictly older."""
    minor_max = [-1] * len(g)
    for p, q in g:
        if minor_max[p] > q:
            return True
        for i in range(p + 1):
            minor_max[i] = max(minor_max[i], q)
    return False


def independent_dominance(g):
    for j in range(len(g) - 1, 0, -1):
        for i in range(j):
            if g[j][0] <= g[i][0] and g[j][1] < g[i][1]:
                return True
    return False


def long_audit():
    # 7-bit fixed-width pair codes; full set equality without tuple storage.
    def key(g):
        code = 0
        for p,q in g:
            code = (code << 7) + p * (p + 1) // 2 + q
        return code
    cache = {}
    counts = Counter()
    for graph, weight in generate(12):
        flag = dominance(graph)
        k = key(graph)
        if k in cache:
            raise ValueError('duplicate reverse key')
        cache[k] = (weight << 1) + flag
        counts['all_live_topologies_above_512'] += 1
        counts['impossible_topologies'] += flag
    for graph, weight in generate_forward(12):
        expect = cache.pop(key(graph), None)
        if expect != (weight << 1) + independent_dominance(graph):
            raise ValueError('forward / reverse twelve-operation audit differs')
    if cache:
        raise ValueError('missing twelve-operation topologies')
    return dict(reduced_operations=12, **counts)


def expanded_diamond(g, r, h, q, m, extra, offsets):
    # Positive monomial dictionaries in independent gap symbols.
    def add(a,b):
        return a+b
    def times(a,b):
        out = Counter()
        for x,c in a.items():
            for y,d in b.items():
                if x & y:
                    raise ValueError('not square-free')
                out[x|y] += c*d
        return out
    def x(i):
        return Counter({1 << i: 1})
    unit = Counter({0:1})
    def binomials(first, stop):
        out = unit
        for i in range(first, stop):
            out = times(out, add(unit,x(i)))
        return out
    a = binomials(0,h)
    b = binomials(h,q)
    c = binomials(q,m)
    bc = times(b,c)
    skipped = add(bc,times(b,x(r)))
    core = add(skipped,times(x(r+1), add(bc,x(m))))
    if extra:
        core = add(core, times(x(r+2),skipped))
    grouped = times(times(a,core),binomials(offsets,len(g)))
    polys = [unit]
    for i,(p,q) in enumerate(g):
        polys.append(add(polys[p],times(x(i),polys[q])))
    if grouped != polys[-1]:
        raise ValueError('diamond factorization differs from original recurrence')
    return tuple(sorted(core))



def diamond(g, j):
    r, = (i for i, (p, q) in enumerate(g) if p != i)
    m = r - 1
    h, q = g[m][1], g[r][1]
    if not (0 <= h < q <= m and q >= m-1 and g[r][0] == m
            and all(g[i] == (i, i) for i in range(m))
            and g[r + 1] == (r + 1, r) and j > m):
        raise ValueError('not the stated diamond')
    offsets = r + 2
    extra = offsets < len(g) and g[offsets] == (offsets, r + 1)
    offsets += extra
    if not all(g[i] == (i, i) for i in range(offsets, len(g))):
        raise ValueError('not the stated pure tail')
    expanded_diamond(g,r,h,q,m,extra,offsets)
    return (h, q-h, m-q, int(extra), len(g)-offsets, j-r)


def audit(db, ledger, receipt, size, history=None):
    left = {g for g, _ in generate(size)}
    right = {g for g, _ in generate_forward(size)}
    if left != right:
        raise ValueError('forward / reverse topologies differ')
    dom = {g for g in left if dominance(g)}
    if dom != {g for g in right if independent_dominance(g)}:
        raise ValueError('dominance proof predicates differ')
    blocked = {g: i for g in left if (i := first_obstruction(g)) is not None}
    if blocked != {g: i for g in right if (i := independent_obstruction(g)) is not None}:
        raise ValueError('proof predicates differ')
    if not set(blocked) <= dom:
        raise ValueError('dominance should include the adjacent obstruction')
    single = {g for g in left if sum(p != i for i,(p,q) in enumerate(g)) == 1}
    solely = set(blocked) & single
    two_levels = {g for g in solely if g[blocked[g]][0] < blocked[g]-1}
    report = dict(reduced_operations=size, all_live_topologies_above_512=len(left),
                  one_omission=len(single), impossible_topologies=len(dom),
                  impossible_by_adjacent_pure_obstruction=len(blocked),
                  dominance_impossible_one_omission=len(dom&single),
                  adjacent_impossible_one_omission=len(solely),
                  adjacent_impossible_one_omission_deeper_than_one_vertex=len(two_levels),
                  adjacent_impossible_multiple_omissions=len(set(blocked)-single))
    if size != 11:
        return report
    def parse(ident):
        a,b = ident.rsplit(':',1)
        return tuple(tuple(t) for t in json.loads(a)), int(b)+1
    with sqlite3.connect(f'{db.resolve().as_uri()}?mode=ro', uri=True) as conn:
        raw = {parse(x) for x, in conn.execute('select id from configs')}
    rawgraphs = {g for g,j in raw}
    report.update(impossible_absent_from_raw_topologies=len(dom-rawgraphs),
                  impossible_present_in_raw_topologies=len(dom&rawgraphs),
                  impossible_present_in_raw_colored_cases=sum(g in dom for g,j in raw),
                  adjacent_impossible_one_omission_absent_from_raw_topologies=len(solely-rawgraphs),
                  adjacent_impossible_one_omission_deep_absent_from_raw_topologies=len(two_levels-rawgraphs))
    if history is not None:
        raw_history = history.read_bytes()
        if raw_history.startswith(b'\x1f\x8b'):
            raw_history = gzip.decompress(raw_history)
        hist = json.loads(raw_history)
        records = hist['records']
        if not {parse(i) for i in records} <= raw:
            raise ValueError('historical ID absent from input')
        hist_dom = {i for i in records if parse(i)[0] in dom}
        hist_direct = {i for i in records if independent_dominance(parse(i)[0])}
        if hist_direct != hist_dom:
            raise ValueError('historical certificate memberships differ')
        prior = {i for i,rec in records.items() if rec['independent_certificate'] is not None}
        newly = hist_dom - prior
        report.update(historical_already_recertified=len(prior),
                      historical_recertified_by_new_rule=len(hist_dom),
                      historical_newly_recertified=len(newly),
                      historical_newly_recertified_ids_sha256=hashlib.sha256(
                          ('\n'.join(sorted(newly)) + '\n').encode()).hexdigest(),
                      historical_still_pending=len(set(records) - (hist_dom | prior)),
                      historical_report_sha256=hashlib.sha256(raw_history).hexdigest(),
                      historical_newly_recertified_fence_capable=sum(bool(records[i]['fence_possible']) for i in newly),
                      historical_newly_recertified_positive_fence_trace=sum(bool(records[i]['fence_trace']) for i in newly))
    data = json.loads(receipt.read_text())
    if data['source_ledger_sha256'] != hashlib.sha256(ledger.read_bytes()).hexdigest():
        raise ValueError('unexpected source CSV')
    known = set(data['ids']) | set(data['previous_ids'])
    with ledger.open() as f:
        ids = [row['id'] for row in csv.DictReader(f) if row['statut'] != 'EXCLUS' and row['id'] not in known]
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate residual')
    if any(parse(i)[0] in dom for i in ids):
        raise ValueError('unexpected new registered exclusion')
    signatures = Counter(diamond(*parse(i)) for i in ids)
    report.update(registered_open=len(ids),
                  registered_same_source_in_omission=sum(diamond(*parse(i))[2]==0 for i in ids),
                  registered_two_sources_in_omission=sum(diamond(*parse(i))[2]>0 for i in ids),
                  registered_optional_feedback=sum(diamond(*parse(i))[3] for i in ids),
                  registered_distinct_uncolored_diamonds=len({s[:-1] for s in signatures}),
                  registered_distinct_diamonds_ignoring_common_prefix_and_tail=len({s[1:4] for s in signatures}),
                  registered_distinct_diamonds_with_phase=len(signatures))
    return report


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--db', type=Path)
    p.add_argument('--ledger', type=Path)
    p.add_argument('--receipt', type=Path, default=ROOT/'xilon_one_skip'/'root-receipt.json')
    p.add_argument('--size', type=int, choices=(11,12), default=11)
    p.add_argument('--history', type=Path, default=ROOT/'xilon_history_audit'/'history.json.gz')
    a = p.parse_args()
    if a.size == 11 and (a.db is None or a.ledger is None):
        p.error('11-operation comparison needs --db and --ledger')
    print(json.dumps(long_audit() if a.size == 12 else audit(a.db,a.ledger,a.receipt,a.size,a.history),indent=2,sort_keys=True))
