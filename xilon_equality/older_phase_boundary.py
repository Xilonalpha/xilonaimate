"""Exact bounded checks and explicit witness for OLDER_PHASE_BOUNDARY.md."""
from itertools import combinations, combinations_with_replacement
from math import prod
import json
from gap_spectrum import check


def labelled_grid(nmax=650, depth=13):
    good = {}
    def dfs(vals, phases):
        if len(vals) >= depth + 1:
            return
        prev = vals[-1]
        for p,q in combinations_with_replacement(range(len(vals)),2):
            z = vals[p]+vals[q]
            if not prev < z <= nmax:
                continue
            if z.bit_length() == prev.bit_length():
                if phases[-1] < 3:
                    dfs(vals+[z],phases+[phases[-1]+1])
            elif z == prev*2:
                dfs(vals+[z],phases+[phases[-1]])
            elif phases[q] == 3 and phases[p] == 1 and z.bit_count() == 7:
                g = vals[q].bit_length()-vals[p].bit_length()
                good[g] = good.get(g,0)+1
    dfs([1],[0])
    assert set(good) == {2}
    return good


def product_grid(t, limit=17):
    m = 1 << (t-2)
    tested = 0
    hits = {}
    def product(gaps):
        return prod(1+(1<<x) for x in gaps)
    for gaps in combinations(range(1,limit+1),t):
        a = product(gaps)
        if a.bit_length() != 1+sum(gaps):
            continue
        for x,y in combinations(gaps,2):
            u = a//product((x,y))
            for h,p in ((x,y),(y,x)):
                for g in range(p,min(h+p,m)+1):
                    r = u << (h+p-g)
                    if r.bit_length() != a.bit_length()-g:
                        continue
                    tested += 1
                    b = a+r
                    if b.bit_length() == a.bit_length()+1 and b.bit_count() == (1<<t)-1:
                        assert p+1 <= g < m
                        hits[g] = hits.get(g,0)+1
    return dict(t=t, max_factor_gap=limit, checked=tested, hits=hits)


if __name__ == "__main__":
    witness = check([1,2,4,5,10,20,40,80,160,165,330,495,575],
                    [[0,0],[1,1],[0,2],[3,3],[4,4],[5,5],[6,6],[7,7],
                     [3,8],[9,9],[9,10],[7,11]],3,1,2)
    print(json.dumps(dict(witness=witness, labelled_grid=labelled_grid(),
                          products=[product_grid(t) for t in range(4,8)]),
                     indent=2,sort_keys=True))
