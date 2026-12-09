"""Integer-only independent arithmetic replay of historical certificates."""
from math import gcd
import json
import sys
from pathlib import Path


def derive(ident):
    graph, b = ident.rsplit(":", 1)
    graph, b = json.loads(graph), int(b)
    if len(graph) != 11 or not 1 <= b <= 9:
        return None

    # Store fixed-point upper bounds using the exact denominator 2**(3*i).
    # At term i, no coefficient shift can exceed 2*(i-parent)+1.
    up = [1]
    leap_prefix = [0]
    run_prefix = [0]
    for i, (x, y) in enumerate(graph, 1):
        if not 0 <= y <= x < i:
            return None
        leap = int(i == b+1 or i == len(graph))
        local = int(x == y == i-1)
        run_prefix.append(run_prefix[-1] + local)
        shifts = []
        for source, extra in ((x, 0), (y, local)):
            earliest_level_diff = leap_prefix[i-1] - leap_prefix[source]
            mandatory_doublings = run_prefix[i] - run_prefix[source+1]
            shifts.append(3 * (i-source) - earliest_level_diff - mandatory_doublings - leap - extra)
        num = (up[x] << shifts[0]) + (up[y] << shifts[1])
        den = 1 << (3*i)
        if num < den:
            scale = gcd(num,den)
            return dict(node=i,upper_n=num//scale,upper_d=den//scale)
        leap_prefix.append(leap_prefix[-1] + leap)
        up.append(min(2*den, num))
    return None


def check(ident, cert):
    return derive(ident) == cert and cert is not None


if __name__ == "__main__":
    d = json.loads(Path(sys.argv[1]).read_text())
    issued = {k:v["independent_certificate"] for k,v in d["records"].items()
              if v["independent_certificate"] is not None}
    assert len(issued) == d["summary"]["independent"]
    for k,c in issued.items():
        if not check(k,c):
            raise SystemExit(f"Rejected certificate: {k}: {c}")
    print(f"Verified independently: {len(issued)}")
