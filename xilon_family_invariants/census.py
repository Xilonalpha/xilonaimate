from collections import Counter
import hashlib
import json
from itertools import combinations
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"xilon_sorted_rises"))
from mass import target_cases,inputs
from quotient import alias_cap, quotient_cap
from bands import polys
from model import shape


def census():
    p=inputs()
    a=p.parse_args()
    a.only=None
    base=(ROOT/'xilon_sorted_rises'/'mass-receipt.json').read_bytes()
    basis=hashlib.sha256(base).hexdigest()
    if basis!='2b8cc04c65fee367065257b6d2b6df3f7c9048bb323f54742048b8b83b0f9491':
        raise ValueError('use the frozen 76-case basis in commit bef37a3')
    C=json.loads(base)
    closed=set(C['newly_proved_ids'])
    result={}
    families={}
    cache={}
    for i,g,j,start,_,_ in target_cases(a):
        if i in closed:continue
        n=len(g);m,r,h,q,z=shape(g,j)
        # Outer pure factors are a proven subset, not a phase equivalence.
        external=tuple(range(h))+tuple(range(r+2+z,n))
        core=(m-h,q-m,int(z))
        rec=cache.get(g)
        if rec is None:
            support=polys(g)[-1]
            cap=len(support)
            for s in external:
                if Counter(x for x in support if not x>>s&1)!=Counter(
                     x^(1<<s) for x in support if x>>s&1):
                    raise ValueError('not an outer factor')
            # All external variables are interchangeable in the terminal
            # polynomial; here only equality branches are credited.
            table={}
            for sizes in ((2,),(3,),(4,),(2,2),(2,3),(3,3),(2,2,2)):
                k=sum(sizes)
                if k>len(external):continue
                blocks=[];a0=0
                for size in sizes:
                    blocks.append(external[a0:a0+size]);a0+=size
                c=alias_cap(support,n,blocks)
                rows=[]
                for b in blocks:
                    for s in b[1:]:
                        r0=tuple(int(x==b[0])-int(x==s) for x in range(n))
                        rows.extend(((r0,0),(tuple(-v for v in r0),0)))
                if quotient_cap(support,n,rows)!=c:
                    raise ValueError('quotient and compressed census disagree')
                table['+'.join(map(str,sizes))]=c
            rec=dict(outer_count=len(external),formal_cap=cap,aliases=table)
            cache[g]=rec
        result[i]=rec
        families.setdefault(str(core), []).append(i)
    if len(result)!=76:raise ValueError('wrong frontier size')
    print(json.dumps(dict(basis_sha256=basis,cases=len(result),families={k:len(v) for k,v in families.items()},
        cases_with_closed_patterns=sum(any(u<=512 for u in v['aliases'].values()) for v in result.values()),
        patterns_closed=dict(Counter(k for v in result.values() for k,b in v['aliases'].items() if b<=512)),
        results=result),indent=2,sort_keys=True))

if __name__=='__main__':census()
