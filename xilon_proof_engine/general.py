"""Finite reduction frontend for an arbitrary fixed number of operations."""
from math import isqrt
from engine import accepts, exponent
from bands import sign, weight


def general_model(graph,levels):
    f=len(graph)
    if f<1 or len(levels)!=f+1 or levels[0]!=0 or any(
            type(a) is not int or type(b) is not int or a>b or b>a+1
            for a,b in zip(levels,levels[1:])) or levels[1]!=0:
        raise ValueError('bad nonempty rise vector')
    P=[(0,)]
    rows=[]
    def row(coeff,b):
        rows.append((tuple(coeff.get(i,0) for i in range(2*f)),b))
    for i,(p,q) in enumerate(graph):
        if not 0<=q<=p<=i:raise ValueError('invalid parent order')
        row({i:-1},0)
        row({f+i:-1},-int(p==q==i))
        row({f+i:-1,**{j:1 for j in range(q+1,i+1)}},0)
        row({f+i:1,**{j:-1 for j in range(q,i+1)}},0)
        a=sum(1<<j for j in range(p+1,i+1))
        b=1<<(f+i)
        if any(m&a for m in P[p]) or any(m&b for m in P[q]):
            raise ValueError('dependency paths are not square-free')
        P.append(tuple(m|a for m in P[p])+tuple(m|b for m in P[q]))
    items=[]; want=[]
    for i,l in enumerate(levels):
        if i:
            items.append([(m,0,1) for m in P[i]]+[(m,0,-1) for m in P[i-1]])
            want.append((1,))
        items.extend(([(m,0,1) for m in P[i]]+[(0,l,-1)],
                      [(m,0,1) for m in P[i]]+[(0,l+1,-1)]))
        want.extend(((0,1),(-1,)))
    items.extend([(m,0,1) for m in pp] for pp in P)
    forms=tuple(sorted({(m,k) for seq in items for m,k,_ in seq}))
    K=f+1
    if max(map(len,items))>=1<<K:
        raise ValueError('improper uniform separation threshold')
    H=isqrt((f**(2*f-1)*4**(f-1))//3**(f-1))
    return dict(graph=graph,levels=levels,P=P,forms=forms,items=items,want=want,rows=rows,
                separation=K,uniform_coordinate_limit=2*f*(f+2)*H)


def verify_point(model,x):
    f=len(model['graph'])
    if len(x)!=2*f or any(type(v) is not int or v<0 for v in x) or not accepts(model['rows'],x):
        raise ValueError('copy geometry violated')
    vals=[]
    for i,row in enumerate(model['items']):
        t=[(exponent((m,c),x),w) for m,c,w in row]
        vals.append(sign(t) if i<len(model['want']) else weight(t))
    valid=all(v in w for v,w in zip(vals,model['want']))
    wt=vals[len(model['want']):]
    return valid,wt


def reconstruct(model,x):
    valid,wt=verify_point(model,x)
    if not valid:raise ValueError('wrong phases or chain order')
    graph=model['graph']; f=len(graph)
    d,g=x[:f],x[f:]
    C=[1]; blocks=[]
    rises=[]
    for i,(p,q) in enumerate(graph):
        a=C[-1]; block=[a]
        for j in range(d[i]):
            a*=2; C.append(a);block.append(a)
        blocks.append(block)
        k=sum(d[q:i+1])-g[i]
        if not 0<=k<len(blocks[q]):raise ValueError('unavailable operand')
        b=blocks[p][-1]+blocks[q][k]
        if not C[-1]<b<2*C[-1] or b.bit_count()!=wt[i+1]:raise ValueError('bad reconstructed operation')
        rises.append(b.bit_length()-C[-1].bit_length())
        C.append(b)
    if rises!=[b-a for a,b in zip(model['levels'],model['levels'][1:])]:
        raise ValueError('incorrect rises')
    return C,rises,wt
