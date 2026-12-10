"""Exact sparse certificates for the binomial tail after the last nonliteral rise."""
from collections import Counter
import json
from pathlib import Path
import sys
from replay import product_trace, replay_chain, require


def support(n):
    bits = []
    while n:
        low = n & -n
        bits.append(low.bit_length()-1)
        n ^= low
    return bits


def certify(values, parents, crosscheck=True):
    checked = replay_chain(values, parents)
    phase = [i-(n.bit_length()-1) for i, n in enumerate(values)]
    cuts = [i for i in range(1, len(values))
            if phase[i] == phase[i-1] and values[i] != 2*values[i-1]]
    require(cuts, "need a nonliteral rise")
    require(min(checked["prefix_deficits"]) >= 0,
            "prefix bound hypothesis has not been verified")
    cut = cuts[-1]
    t = phase[cut]
    require(t >= 1, "a nonliteral rise cannot precede the first small step")
    s = phase[-1]
    D = checked["deficit"]
    b = max(t+2, 2+D.bit_length())
    small = {phase[i]: i for i in range(1, len(values)) if phase[i] > phase[i-1]}
    if s == t:
        pivot = cut
    elif s <= b-1:
        pivot = small[s]
    else:
        pivot = small[b-1]
    # The sufficient threshold is j >= b, except the first post-cut small
    # must be included in the anchor (j >= t+2).
    G, u = [], 0
    base = pivot
    for j in range(phase[pivot]+1, s+1):
        i = small[j]
        p,q = sorted(parents[i-1])
        require(base <= p < q == i-1, "forced same-phase tail missing")
        require(values[p] == values[base] << (p-base) and
                values[q] == values[base] << (q-base), "tail operands are not shifts")
        G.append(q-p)
        u += p-base
        base = i
    u += len(values)-1-base
    # Original theorem applies to all D, but large D verification could be
    # expensive as the raw labelled term count can grow exponentially.
    A = support(values[pivot])
    d = checked["prefix_deficits"][pivot]
    cut_d = checked["prefix_deficits"][cut]
    if D <= 1 and s>t:
        h = small[t+1]
        post = sum(p>=cut for p in parents[h-1])
        require(post >= 1, "last cut is not live at the first small step")
        require(cut_d <= checked["prefix_deficits"][h],
                "near-extremal anchor cannot repair cut deficit")
        if cut_d:
            require(D == 1 and s == t+1 and post == 1,
                    "deficient cut must feed exactly one operand at the terminal small step")
    residual = D - (d << len(G))
    require(residual >= 0, "negative carry budget")
    raw = Counter({x:1 for x in A})
    for g in G:
        raw.update({x+g:m for x,m in tuple(raw.items())})
    repeated = [(x,m) for x,m in sorted(raw.items()) if m > 1]
    if residual == 0:
        require(not repeated, "expected no collision")
    if residual == 1:
        require(len(repeated) == 1 and repeated[0][1] == 2, "expected a single collision")
        z = repeated[0][0]
        require(z+1 not in raw, "expected an empty successor")
    if crosscheck:
        result = product_trace(G,A)
        require(result["deficit"] == residual, "independent carry replay disagrees")
        require(tuple(x+u for x in result["support"]) == tuple(support(values[-1])),
                "independent endpoint support disagrees")
    return dict(cuts=len(cuts), last_cut=cut, last_cut_phase=t, anchor=pivot,
                anchor_value=values[pivot], anchor_deficit=d, last_cut_deficit=cut_d,
                s=s, D=D, gaps=G, shift=u, suffix_carry_budget=residual,
                repeated_positions=repeated)


if __name__ == "__main__":
    data = json.loads(Path(sys.argv[1]).read_bytes())
    print(json.dumps(certify(data["values"], data["parents"]), sort_keys=True))
