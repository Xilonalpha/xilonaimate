"""Count added necessary rows without treating them as proof exclusions."""
import json
from collections import Counter
import screen3
from copy_windows import projected,cyclic,phase_caps
from family_heads import domain
from cross_order import dominator
from scope3 import WORK
def main():
    H=Counter();N=Counter()
    for l in (WORK/'open.jsonl').open():
        g,j,m=json.loads(l);g=tuple(map(tuple,g));n=len(g)
        A=dict(dominator(g,j,domain(g,'colored',j)))
        for f in (projected,cyclic,phase_caps):
            B=dict(f(g,j))
            if any(k not in A or B[k]<A[k] for k in B):
                H[f.__name__]+=1;N[f.__name__]+=m
            A=B
    print(json.dumps(dict(heads=dict(H),configurations=dict(N)),indent=2,sort_keys=True))
if __name__=='__main__':main()
