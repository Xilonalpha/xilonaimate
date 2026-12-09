"""Reconcile historical reports and recheck a subset without any prefix theorem."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import sqlite3

REPORTS = (344,386,388,433,434,435,436,437,438,439,440,441,443,446,447,448,
           470,471,474,476,479,490,502,503)
FENCES = dict.fromkeys((437,438,439),6) | dict.fromkeys((440,441,443,470,471,474,476,479),8)


def record_id(row):
    if isinstance(row,str):
        return row
    if "id" in row:
        return row["id"]
    return json.dumps(row["edges"], separators=(",",":")) + ":" + str(row["b"])


def independent_bound(edges, b):
    """Normalized mantissa bound; equality to 1 is not rejected."""
    rises = {b+1, len(edges)}
    # d_t is the preceding doubling run at operation t. When both parents
    # are from the immediately preceding block, a non-consecutive-doubling
    # operation needs distinct copies: equal lower copies cannot exceed peak.
    mandatory = {i for i,(p,q) in enumerate(edges,1) if p == q == i-1}
    upper = [Fraction(1)]
    for i,(p,q) in enumerate(edges,1):
        gap = lambda k: sum(t in rises for t in range(k+1,i)) + sum(
            t in mandatory for t in range(k+2,i+1))
        bound = upper[p]/(1 << (gap(p) + (i in rises))) + upper[q]/(
            1 << (gap(q) + (i in rises) + (i in mandatory)))
        if bound < 1:
            return dict(node=i, upper_n=bound.numerator, upper_d=bound.denominator)
        upper.append(min(Fraction(2),bound))
    return None


def audit(source):
    source = source.resolve()
    reports = {}
    history = {}
    for number in REPORTS:
        input_file = source / f"results{number}.json"
        data = input_file.read_bytes()
        reports[str(number)] = hashlib.sha256(data).hexdigest()
        report = json.loads(data)
        rows = [report] if number == 490 else report["rejected"]
        for row in rows:
            ident = record_id(row)
            h = history.setdefault(ident,dict(reports=[], fence_possible=[], fence_trace=[]))
            h["reports"].append(number)
            if number in FENCES:
                h["fence_possible"].append([number,FENCES[number]])
            if isinstance(row,dict):
                for key,count in row.get("reasons",{}).items():
                    if key.startswith("prefix") and count > 0:
                        h["fence_trace"].append([number,key,count])
    with sqlite3.connect(f"{(source/'checkpoint410.sqlite').as_uri()}?mode=ro", uri=True) as db:
        raw = dict(db.execute("select id,weight from configs"))
    assert len(raw) == 39198 and len(history) == 8559 and history.keys() <= raw.keys()
    for ident,h in history.items():
        edges,b = ident.rsplit(":",1)
        edges,b = json.loads(edges), int(b)
        assert len(edges) == 11 and 1 <= b <= 9
        assert all(0 <= q <= p < i for i,(p,q) in enumerate(edges,1))
        assert {k for pair in edges for k in pair} == set(range(len(edges)))
        h["independent_certificate"] = independent_bound(edges,b)
    count = lambda k: sum(bool(h[k]) for h in history.values())
    summary = dict(historical=len(history), fence_capable=count("fence_possible"),
                   positive_fence_trace=count("fence_trace"), independent=count("independent_certificate"))
    summary["independent_among_fence_capable"] = sum(
        bool(h["fence_possible"] and h["independent_certificate"]) for h in history.values())
    summary["independent_among_positive_fence_trace"] = sum(
        bool(h["fence_trace"] and h["independent_certificate"]) for h in history.values())
    summary["unrecertified"]=summary["historical"]-summary["independent"]
    return dict(schema="xilon-historical-audit-v1", summary=summary, report_sha256=reports, records=history)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("source",type=Path)
    parser.add_argument("out",type=Path)
    args=parser.parse_args()
    out=audit(args.source)
    args.out.write_text(json.dumps(out,sort_keys=True,separators=(",",":"))+"\n")
    print(json.dumps(out["summary"],sort_keys=True))
