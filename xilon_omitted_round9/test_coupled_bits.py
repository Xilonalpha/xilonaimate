"""Small exact differential checks for the coefficient envelope."""
from itertools import product
from coupled_bits import by_prefix,by_digits,frontier,future,shape_runs

for B in range(256):
    q=[x.bit_count() for x in range(B+1)]
    direct=tuple(max(x for x in range(B+1) if q[x]>=j) for j in range(max(q)+1))
    assert by_prefix(B)==by_digits(B)==direct
for B in [(3,4,2),(7,8,2),(5,6,9,2)]:
    A={}
    for v in product(*(range(b+1) for b in B)):
        j=sum(x.bit_count() for x in v);w=2*v[0]+sum(v[1:])
        A[j]=max(w,A.get(j,-1))
    M={j:max(w for r,w in A.items() if r>=j) for j in range(max(A)+1)}
    assert dict(frontier(B))==dict(frontier(B,True))==M
for n in range(6):
    for mask in range(1<<n):
        for a,b in [(2,3),(7,13),(251,312)]:
            assert future(a,b,mask,n,False)==future(a,b,mask,n,True)
for k in range(1,9):
    for mask in range(1<<(k-1)):
        assert shape_runs.forward(k,mask)==shape_runs.backward(k,mask)
print('coefficient maxima, convolution, and suffix envelopes checked')

# Compare the joint table with actual shortest-or-not addition chains.
# Integer cross multiplication avoids floating-point tolerances.
from coupled_bits import boundaries
import random
rng=random.Random(1371)
T=boundaries(8,False)
done=0
for _ in range(1200):
    a=[1]
    run=[]
    def test_run(run,a):
        if not run:return 0
        start=run[0]-1;k=len(run);peak=a[start]
        if k not in T:return 0
        W=max(x.bit_count() for x in a[:start+1])
        W_new=max(x.bit_count() for x in a[:run[-1]+1])
        end=a[run[-1]]
        assert any(w*W>=W_new and b*peak>=2*end for w,b in T[k])
        return 1
    for _ in range(20):
        z=a[-1]
        if rng.randrange(3)==0 or len(a)==1:v=2*z
        else:
            q=[x+y for i,x in enumerate(a) for y in a[:i+1] if z<x+y<2*z]
            v=rng.choice(q) if q else 2*z
        if v==2*z:
            done+=test_run(run,a);run=[]
        else:run.append(len(a))
        a.append(v)
    done+=test_run(run,a)
assert done>5000
print(f'{done} complete physical runs validated against their joint envelope')
