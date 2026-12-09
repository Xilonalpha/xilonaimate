"""Find independent multiplicative components of a square-free polynomial."""
from collections import defaultdict

def components(terms,n):
    terms=set(terms);live=set(range(n));out=[]
    while live:
        comp={live.pop()}
        while True:
            new={i for i in live if any(not any((m>>i&1 and m>>j&1) for m in terms) for j in comp)}
            if not new:break
            live-=new;comp|=new
        out.append(comp)
    one=sorted(next(iter(c)) for c in out if len(c)==1)
    groups=[tuple(sorted(c)) for c in out if len(c)>1]+([tuple(one)] if one else [])
    masks=[sum(1<<i for i in c) for c in groups]
    projected=[{m & k for m in terms} for k in masks]
    prod={0}
    for b in projected:
        prod={x|y for x in prod for y in b}
    if prod!=terms:
        return [(tuple(range(n)),terms,len(terms)==1<<n)]
    return [(g,m,len(m)==1<<len(g)) for g,m in zip(groups,projected)]

def capped(factors,lo,hi):
    W=1
    for indices,terms,pure in factors:
        if pure:
            a=b=1
            g=1;m=0
            for i in indices:
                if lo[i]==hi[i]:g*=1+(1<<lo[i]);m+=1
            w=g.bit_count()<<(len(indices)-m)
            for i in indices:
                if hi[i] is not None:
                    q=1<<hi[i];a*=q+1;b*=q
            # Replay covers precisely effective small-step counts through 9.
            for k in range(1,len(indices)):
                if len(indices)-k<=9 and a>=b<<k:w=min(w,1<<(len(indices)-k))
        else:
            fixed=sum(1<<i for i in indices if lo[i]==hi[i])
            scale=sum(lo[i] for i in indices if lo[i]==hi[i])
            groups=defaultdict(int)
            for t in terms:
                e=scale-sum(lo[i] for i in indices if (t&fixed)>>i&1)
                groups[t&~fixed]+=1<<e
            w=sum(z.bit_count() for z in groups.values())
        W*=w
    return W
