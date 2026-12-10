"""Independent integer controls for the recovered experiments 391, 562 and 609."""
from collections import Counter
import json
from itertools import combinations_with_replacement
from pathlib import Path
from zipfile import ZipFile

def carry_controls():
    r=Counter(pairs=0,overflow=0,minimal_carry=0,strict_mantissa_bound=0,failures=0)
    for a in range(1,1024):
        h=a.bit_length()-1
        for b in range(1,a+1):
            r['pairs']+=1
            s=a+b
            # Every carry-out position set in this mask, directly by bit identity.
            q=(a^b^s)>>1
            c=q.bit_count()
            assert c==a.bit_count()+b.bit_count()-s.bit_count()
            assert ((a&b)|((a^b)&(q<<1)))==q
            if s.bit_length()!=h+2:continue
            r['overflow']+=1
            l=b.bit_length()-1
            req=((1<<(h-l+1))-1)<<l
            assert q&req==req
            if q==req:
                assert s < (1<<(h+1))+(1<<l)
                r.update(['minimal_carry','strict_mantissa_bound'])
    return dict(r)

def products(stop=10):
    counts=Counter(); maxima={}; witness={}
    stack=[((),1,1)]
    while stack:
        ks,N,D=stack.pop()
        m=len(ks)
        if N>=2*D:
            counts[m]+=1
            h=N.bit_count() # no need to reduce the dyadic denominator
            assert h<=1<<(m-1)
            if h>maxima.get(m,0) or (h==maxima.get(m,0) and ks<witness[m]):
                maxima[m]=h;witness[m]=ks
            continue
        if m==stop:continue
        k=ks[-1] if ks else 1
        while True:
            p=1<<k
            r=stop-m
            if N*pow(p+1,r)<2*D*pow(p,r):break
            stack.append((ks+(k,),N*(p+1),D*p))
            k+=1
    return dict(first_crossings=dict(counts),maximum_weights=maxima,lexicographic_witnesses=witness)

def unshifted_three():
    counts=Counter()
    def go(rows,left):
        for p,q in combinations_with_replacement(range(len(rows)),2):
            c=rows[p]+rows[q]
            if left==1:
                counts[sum(((c>>(4*j))&15).bit_count() for j in range(6))]+=1
            else:go(rows+[c],left-1)
    go([1<<(4*j) for j in range(6)],3)
    assert sum(counts.values())==21*28*36 and max(counts)==4
    return dict(counts)

def multiplication(rows):
    # Direct convolution of normalized prefix bits in integer columns.
    def merge_floor(A,B,k):
        width=2*k+1
        right=[i for i in range(k+1) if B>>i&1]
        left=[i for i in range(k+1) if A>>i&1]
        C=[0]*width
        for i in left:
            for j in right:C[i+j]+=1
        count=sum(C[k:])
        packed=sum(x<<i for i,x in enumerate(C[k:]))
        inbound=max(0,(2<<k)-packed)
        return max(len(left)*len(right)-(A*B).bit_count(),
                   count+2*inbound-(packed+inbound).bit_count())
    assert len(rows)==36
    want={(a,b) for a,b in combinations_with_replacement(range(8,16),2)}
    out=[]
    for r in rows:
        a,b=(int(x,2) for x in r['key'].split('/'))
        want.remove((a,b))
        if (a+1)*(b+1)<=128:
            assert r['impossible'] is True
            out.append(dict(key=r['key'],impossible=True))
            continue
        k=r['depth']; base=1<<(k-3)
        low=10**9;np=0
        for A in range(a*base,(a+1)*base):
            for B in range(max(A,b*base),(b+1)*base):
                if (A+1)*(B+1)<=1<<(2*k+1):continue
                np+=1;low=min(low,merge_floor(A,B,k))
        X,Y=r['a'],r['b']
        actual=X.bit_count()*Y.bit_count()-(X*Y).bit_count()
        assert tuple(sorted((X>>(X.bit_length()-4),Y>>(Y.bit_length()-4))))==(a,b)
        assert X*Y >= 1<<(X.bit_length()+Y.bit_length()-1)
        assert low==actual==r['loss']==r['certified_bound'] and np==r['pairs']
        out.append(dict(key=r['key'],loss=low,witness=[X,Y],pairs=np,depth=k))
    assert not want
    return dict(certified=sum('loss' in r for r in out),impossible=sum('impossible' in r for r in out),
                pairs=sum(r.get('pairs',0) for r in out),rows=out)


if __name__=='__main__':
    import sys
    p=Path(sys.argv[1])
    with ZipFile(p) as z:
        old=json.loads(z.read('results391.json'))
    with ZipFile(sys.argv[2]) as z:
        table=json.loads(z.read('results330.json'))
    prod=multiplication(table['rows'])
    assert all(prod[k]==table[k] for k in ('certified','impossible','pairs'))
    r=carry_controls()
    assert r==old
    print(json.dumps(dict(carry=r,binomial=products(),unshifted_three=unshifted_three(),multiplication=prod),
                     indent=2,sort_keys=True))
