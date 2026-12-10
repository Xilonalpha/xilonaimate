"""Cross-check affine suffixes and first-run bounds on physical integers."""
from coupled_first import suffix,first_table,first_run
from coupled_bits_fast import suffixes,future,boundaries
from itertools import product
import random

for k in range(1,8):
    for m in range(1<<(k-1)):
        A=suffixes(k,m,False);B=suffixes(k,m,True)
        assert A==B
        for t in range(1,k+1):
            x,y,c=A[t]
            for a,b in [(2,3),(12,17)]:
                assert a*x+b*y+c==future(a,b,m>>(t-1),k-t,False)
for k in range(7):
    for q in product(range(3),repeat=k):
        assert suffix(q,False)==suffix(q,True)
        for init in (False,True):
            assert first_run.first(init,q,False)==first_run.first(init,q,True)
T=first_table(8,False)
assert T==first_table(8,True)
rng=random.Random(1371)
for _ in range(2000):
    d=rng.randrange(1,8)
    a=[1<<i for i in range(d+1)];P=a[-1]
    k=rng.randrange(1,9)
    for _ in range(k):
        x,y=rng.choice([(x,y) for i,x in enumerate(a) for y in a[:i+1] if a[-1]<x+y<2*a[-1]])
        a.append(x+y)
    W=max(x.bit_count() for x in a)
    assert any(w>=W and b*P>=4*a[-1] for w,b in T[k])
print('all small affine maps and 2,000 physical first runs checked')
