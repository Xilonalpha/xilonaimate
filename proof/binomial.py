"""Finite integer certificate for nine small steps in the single-source-block family.

Input exponents are positive and mathematically unbounded. At each node the
maximum remaining normalized factor decreases strictly in the next exponent;
the first impossible exponent cuts off the entire infinite tail.
"""
import json
from pathlib import Path
C=9

def problem(m,count):
    D=m-count; states=[]
    assert D>=0
    def visit(P,R,start,ts):
        k=len(ts)
        d=dict(prefix=list(ts),weight=P.bit_count())
        states.append(d)
        if k>=D and P.bit_count() <= (1<<(k-D)):
            d['kind']='weight';return
        if P >= (2<<(R+D)):
            d['kind']='upper_level';return
        assert k<m,'unresolved complete product'
        assert P<(1<<(R+D)),'unresolved unbounded tail'
        t=start
        while True:
            x=1<<t
            if P*(x+1)**(m-k) < (1<<(R+D))*x**(m-k):
                d['kind']='branch';d['cutoff']=t;return
            visit(P*(x+1),R+t,t,ts+(t,))
            t+=1
    visit(1,0,1,())
    return states

def make_control():
    values=[1];ops=[]
    for r in (1,2,4,8,16,32,64,128,256,1,1):
        previous=len(values)-1
        for _ in range(r):
            i=len(values)-1
            ops.append((i,i));values.append(values[-1]*2)
        i=len(values)-1
        ops.append((i,previous));values.append(values[i]+values[previous])
    return dict(values=[hex(a) for a in values],parents=ops)

assert 3**22<2**35
d=dict(small_steps=C,finite={str(m):problem(m,C) for m in range(9,22)},smaller={str(s):{str(m):problem(m,s) for m in range(s,22)} for s in range(C)},analytic={'min_reduced_steps':9,'first_impossible_high_count':22,'reason':'3**22 < 2**35; ratio falls by factor 3/4 for every larger m'},positive_control=make_control())
Path('binomial_certificate.json').write_text(json.dumps(d,separators=(',',':'))+'\n')
print({int(m):len(states) for m,states in d['finite'].items()})
