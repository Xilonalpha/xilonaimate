"""Small exact replayer for Knuth–Stolarsky deficit witnesses.

This module verifies finite witnesses, not the unrestricted theorem.
It reuses the XILON PROOF ENGINE's sparse block scorer.
"""
from collections import Counter
import heapq
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "xilon_proof_kernel"))
from check import concrete_score, require


def carries(a, b):
    """Count outgoing binary carries directly, not via a weight subtraction."""
    x = y = 0
    while a or b or x:
        x = ((a & 1) + (b & 1) + x) // 2
        y += x
        a >>= 1
        b >>= 1
    return y


def replay_chain(values, parents):
    require(bool(values) and values[0] == 1, "chain must start at one")
    require(len(parents) == len(values)-1, "wrong parent count")
    require(all(type(x) is int and x > 0 for x in values), "bad chain value")
    s = [0]
    W = [v.bit_count() for v in values]
    C = [0]
    kind = ["root"]
    for i, pair in enumerate(parents, 1):
        require(isinstance(pair, (list, tuple)) and len(pair) == 2, "bad parent pair")
        p, q = pair
        require(type(p) is int and type(q) is int and 0 <= p < i and 0 <= q < i,
                "parent out of chronological order")
        n, m = values[i], values[i-1]
        require(n > m and n == values[p]+values[q], "invalid chain addition")
        rises = n.bit_length()-m.bit_length()
        require(rises in (0, 1), "invalid binary level increment")
        s.append(s[-1] + int(rises == 0))
        c = carries(values[p], values[q])
        require(c == W[p]+W[q]-W[i], "carry computations disagree")
        C.append(c)
        kind.append("small" if not rises else "double" if n == 2*m else "cut")
    d = [(1 << a)-b for a, b in zip(s, W)]
    mu = [0]*len(values)
    mu[-1] = 1
    rows = []
    cost = 0
    for i in range(len(values)-1, -1, -1):
        if not mu[i]:
            continue
        if kind[i] == "small":
            p, q = parents[i-1]
            phase_loss = (1 << s[i])-(1 << s[p])-(1 << s[q])
            require(phase_loss >= 0, "negative small-step phase cost")
            require(d[i] == d[p]+d[q]+phase_loss+C[i], "incorrect local deficit")
            mu[p] += mu[i]
            mu[q] += mu[i]
            cost += mu[i]*(phase_loss+C[i])
            rows.append(dict(vertex=i, kind="small", multiplicity=mu[i],
                             phase_loss=phase_loss, carries=C[i]))
        elif kind[i] == "double":
            require(d[i-1] == d[i], "literal doubling changed deficit")
            mu[i-1] += mu[i]
        else:
            cost += mu[i]*d[i]
            row = dict(vertex=i, kind=kind[i], multiplicity=mu[i],
                       deficit=d[i], weight=W[i])
            if kind[i] == "cut":
                p, q = parents[i-1]
                gap = values[i].bit_length() - min(values[p].bit_length(), values[q].bit_length())
                require(C[i] >= gap, "carry does not cover the leading-level gap")
                row.update(parents=[p, q], leading_gap=gap, carries=C[i],
                           parent_deficits=[d[p], d[q]])
            rows.append(row)
    require(cost == d[-1], "incorrect cut decomposition")
    ans = dict(s=s[-1], f=sum(k not in ("root","double") for k in kind),
               weight=W[-1], deficit=d[-1], prefix_deficits=d,
               cut_defects_nonnegative=all(v.get("deficit", 0) >= 0 for v in rows),
               ledger=rows)
    if ans["cut_defects_nonnegative"]:
        for v in rows:
            if v["kind"] != "cut":
                continue
            p, q = v["parents"]
            t = v["vertex"]
            slack = d[-1] // v["multiplicity"]
            bound = (1 << s[p]) + (1 << s[q]) - (1 << s[t]) + slack
            require(v["leading_gap"]+d[p]+d[q] <= bound, "borrow-gap budget failed")
            v["borrow_gap_budget"] = bound
    if ans["s"] == ans["f"]:
        require(all(v >= 0 for v in d), "invalid deficit in the no-rise subfamily")
        if s[-1] >= 2 and d[-1] < (1 << (s[-1]-2)):
            require(all(v.get("phase_loss", 0) == 0 for v in rows), "stale parent near saturation")
            require(d[-1] == sum((1 << (s[-1]-s[i])) * C[i]
                                 for i, typ in enumerate(kind) if typ == "small"),
                    "incorrect weighted suffix carry budget")
    return ans


def sparse_carries(coeff):
    """Normalize a multiset of bit positions by exact carry replay."""
    require(all(type(k) is int and k >= 0 and type(v) is int and v > 0
                for k, v in coeff.items()), "bad sparse coefficients")
    C = Counter(coeff)
    pending = list(C)
    heapq.heapify(pending)
    support = []
    moves = []
    while pending:
        t = heapq.heappop(pending)
        m = C.pop(t)
        if m & 1:
            support.append(t)
        v = m // 2
        if v:
            moves.append((t, v))
            if t+1 not in C:
                heapq.heappush(pending, t+1)
            C[t+1] += v
    require(len(support)+sum(v for _,v in moves) == sum(coeff.values()),
            "carry ledger does not conserve mass")
    return support, moves


def product_trace(gaps, anchor=(0,)):
    """Sparse product of an anchor and pure binomial factors."""
    require(all(type(d) is int and d > 0 for d in gaps), "bad gap")
    require(len(set(anchor)) == len(anchor) and bool(anchor) and
            all(type(t) is int and t >= 0 for t in anchor), "bad anchor")
    C = Counter(anchor)
    for d in gaps:
        C.update({t+d: v for t, v in tuple(C.items())})
    bits, moves = sparse_carries(C)
    sign, w = concrete_score(C)
    require(sign == 1 and w == len(bits), "PROOF ENGINE block scorer disagrees")
    D = len(anchor)*(1 << len(gaps))-w
    require(D == sum(v for _,v in moves), "incorrect product deficit")
    out = dict(weight=w, deficit=D, carries=moves, support=bits,
               repeated_positions=[(t,v) for t,v in sorted(C.items()) if v>1])
    if tuple(anchor) == (0,):
        G=sum(gaps)
        central = G%2==0 and [(G//2,2)] == out["repeated_positions"]
        one = central and not C.get(G//2+1)
        require(one == (D==1), "deficit-one criterion disagrees")
        if D>0 and len(gaps)>3*(D.bit_length()-1):
            require(max(C.values())<=2, "collision multiplicity violates distance bound")
        out["central_deficit_one"] = one
        out["pure_chain_realizable"] = bits[-1]==G
    return out


if __name__ == "__main__":
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("certificate",type=Path)
    a=p.parse_args()
    q=json.loads(a.certificate.read_bytes())
    print(json.dumps(replay_chain(q["values"],q["parents"]),indent=2,sort_keys=True))
