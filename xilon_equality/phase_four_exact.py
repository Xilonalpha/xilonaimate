"""Exact finite certificate for PHASE_FOUR_EXACT.md (standard library only)."""
from collections import Counter
from itertools import combinations, product
import json
from replay import replay_chain

M = 8


def exponents(x, y, z, p, g):
    return [u+v for u in (0,x,y,x+y) for v in (0,p,z+g-p,z+g)]


def sparse_weight(positions):
    # Independent column-by-column carry normalization; duplicates retained.
    c = Counter(positions)
    bit = min(c)
    end = max(c)
    carry = weight = 0
    lead = -1
    while bit <= end or carry:
        total = c[bit] + carry
        if total & 1:
            weight += 1
            lead = bit
        carry = total // 2
        bit += 1
    return weight,lead


def compression(triple):
    order = sorted(range(3),key=triple.__getitem__)
    x,y,z = [triple[i] for i in order]
    a,b,c = x,y-x,z-y
    u,v = min(a,c),abs(a-c)
    u,v,b = min(u,M),min(v,M),min(b,M)
    a,c = (u+v,u) if a >= c else (u,u+v)
    out = [None]*3
    for i,w in zip(order,(a,a+b,a+b+c)):
        out[i] = w
    return tuple(out)


def trailing_signature(ea, eb):
    # Compare each sum's binary weight and top relative to max raw exponent.
    return tuple((w,l-max(e)) for e in (ea,eb) for w,l in [sparse_weight(e)])


def compression_crosscheck():
    values = (0,1,2,7,8,9,15,16,17,32,63)
    count = 0
    for t in product(values,repeat=3):
        for g,p in ((2,1),(2,2),(3,1),(3,2),(3,3)):
            a = exponents(*t,p,g)
            aa = exponents(*compression(t),p,g)
            assert trailing_signature(a,a+[q+t[2] for q in (0,t[0],t[1],t[0]+t[1])]) == trailing_signature(
                aa,aa+[q+compression(t)[2] for q in (0,compression(t)[0],compression(t)[1],sum(compression(t)[:2]))])
            count += 1
    return count


def chain_witness(x,y,z,p,g):
    vals = [1]
    parents = []
    def add(i,j):
        vals.append(vals[i]+vals[j])
        parents.append([i,j])
        return len(vals)-1
    def step(gap):
        base = len(vals)-1
        for _ in range(gap):
            add(len(vals)-1,len(vals)-1)
        return add(base,len(vals)-1)
    step(x); step(y)
    r = len(vals)-1+z
    step(z+g-p)
    a = step(p)
    add(a,r)
    replay = replay_chain(vals,parents)
    phases = [i+1-v.bit_length() for i,v in enumerate(vals)]
    assert phases[a] == 4 and phases[r] == 2 and phases[-1] == 4
    assert vals[a].bit_length()-vals[r].bit_length() == g
    assert replay["f"] == 5 and replay["s"] == 4
    return dict(A=vals[a],R=vals[r],B=vals[-1],weight=vals[-1].bit_count(),
                x=x,y=y,z=z,p=p,g=g,chain=vals,parents=parents)


def certificate():
    expected = {(2,1):14,(2,2):12,(3,1):12,(3,2):12,(3,3):7}
    rows = []
    for (g,p),cap in expected.items():
        hist = Counter()
        for x,y in combinations(range(1,4*M+1),2):
            P = (1+(1<<x))*(1+(1<<y))
            for z in range(4*M+1):
                h = z+g-p
                if h == 0 or len({x,y,h,p}) != 4:
                    continue
                A = P*(1+(1<<h))*(1+(1<<p))
                B = A+(P<<z)
                G = x+y+z+g
                ea = exponents(x,y,z,p,g)
                eb = ea+[z+q for q in (0,x,y,x+y)]
                assert (A.bit_count(),A.bit_length()-1) == sparse_weight(ea)
                assert (B.bit_count(),B.bit_length()-1) == sparse_weight(eb)
                if A.bit_length() == G+1 and B.bit_length() == G+2:
                    hist[B.bit_count()] += 1
        assert max(hist) == cap
        rows.append(dict(g=g,p=p,max_weight=cap,histogram=dict(hist)))
    w2 = chain_witness(2,10,4,1,2)
    w3 = chain_witness(2,5,4,1,3)
    assert w2["weight"] == 14 and w3["weight"] == 12
    return dict(bound=4*M,rows=rows,witnesses=[w2,w3],
                compression_crosschecks=compression_crosscheck())


if __name__ == "__main__":
    print(json.dumps(certificate(),indent=2,sort_keys=True))
