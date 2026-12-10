"""Compact checker for the arbitrary-s nonbinomial deficit-one family."""
import argparse
import json
from replay import require, replay_chain

ANCHOR = dict(values=[1, 2, 4, 8, 12, 13, 26, 39],
              parents=[(0,0), (1,1), (2,2), (3,2), (4,0), (5,5), (6,5)])


def certificate(s):
    require(type(s) is int and s >= 3, "the family starts at s=3")
    return dict(schema="xilon.equality.anchored-grid.v1", s=s, grid_stride=16,
                grid_count=1 << (s-3), translate_offset=3, modular_obstruction=[13,5])


def replay_family(q):
    require(isinstance(q, dict) and type(q.get("s")) is int, "bad family certificate")
    s=q["s"]
    require(q == certificate(s), "bad anchored-grid descriptor")
    a=replay_chain(**ANCHOR)
    require(a["s"]==2 and a["f"]==3 and a["weight"]==4, "bad anchor certificate")
    A=ANCHOR["values"][-1]
    B=[k for k in range(A.bit_length()) if A>>k&1]
    d=q["grid_stride"];b=q["translate_offset"];g=q["grid_count"]
    require(g > 0 and not (g & (g-1)) and d > max(B)-min(B), "not a separated binary grid")
    require(b > 0 and d+b > max(B)-min(B), "adjacent grid blocks could overlap")
    L=d*(g-1)
    join=set(B).intersection(t+b for t in B)
    require(len(join)==1, "wrong boundary overlap count")
    e=next(iter(join))
    require(e+1 not in B and e+1-b not in B and e+1<b+d+min(B), "carry can escape its boundary")
    require(L+e+1 < 2*L+b+max(B), "the leading bit can change")
    p,m=q["modular_obstruction"]
    require(A%p==0 and A%m!=0, "wrong anchor divisibility")
    order=lambda mod: next(k for k in range(1,mod) if pow(2,k,mod)==1)
    op,om=order(p),order(m)
    require(op==12 and om==4 and op%om==0, "wrong binomial divisibility implication")
    require([k%om for k in range(op) if pow(2,k,p)==p-1]==[2] and
            pow(2,2,m)==m-1, "wrong forbidden gap residue")
    require(d%om==0 and (L+b)%om!=2, "forbidden gap residue appears")
    return dict(s=s, weight=len(B)*2*g-1, deficit=1, unique_carry_at=L+e,
                f=s+1, binomial_representation=False)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("s",type=int)
    a=p.parse_args()
    q=certificate(a.s)
    print(json.dumps(dict(certificate=q,replay=replay_family(q)),indent=2,sort_keys=True))
