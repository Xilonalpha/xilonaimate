"""Audit an upper superset of ordered live reduced DAGs, not realizability."""
import argparse
import json
from pathlib import Path
import sqlite3

PAIRS=((0,0),(1,0),(2,0),(3,3),(4,4),(5,5),(6,6),(7,7),(8,5),(9,9),(10,10))
RUNS=(3,3,1,4,2,4,4,3,1,4,2)
COPIES=((3,0),(3,3),(1,1),(4,1),(2,0),(4,0),(4,1),(3,2),(1,0),(4,2),(2,0))


def generate(f, threshold=512):
    exp=[0]*f+[1]
    edges=[None]*f

    def visit(i,bound):
        if i==0:
            yield tuple(edges),bound
            return
        need=exp[i]
        if not need:
            return
        exp[i]=0
        base=bound-(need<<i)
        for p in range(i-1,-1,-1):
            if p<i-1 and not exp[i-1]:
                break
            exp[p]+=need
            for q in range(p,-1,-1):
                b=base+(need<<p)+(need<<q)
                if b<=threshold:
                    break
                exp[q]+=need
                edges[i-1]=(p,q)
                yield from visit(i-1,b)
                exp[q]-=need
            exp[p]-=need
        exp[i]=need

    if (1<<f)>threshold:
        yield from visit(f,1<<f)


def generate_forward(f, threshold=512):
    weights=[1]
    edges=[]
    def visit(unused,peak):
        depth=len(edges)
        remaining=f-depth
        if (peak<<remaining)<=threshold or unused.bit_count()>remaining+1:
            return
        if not remaining:
            if weights[-1]>threshold:
                yield tuple(edges),weights[-1]
            return
        for p in range(len(weights)):
            for q in range(p+1):
                out=weights[p]+weights[q]
                if (max(peak,out)<<(remaining-1))<=threshold:
                    continue
                if remaining==1 and out<=threshold:
                    continue
                edges.append((p,q)); weights.append(out)
                mask=(unused & ~((1<<p)|(1<<q))) | (1<<(depth+1))
                yield from visit(mask,max(peak,out))
                weights.pop(); edges.pop()
    yield from visit(1,1)


def witness():
    values=[1]
    chain=[1]
    rises=[]
    for j,((p,q),run,(u,v)) in enumerate(zip(PAIRS,RUNS,COPIES),1):
        for _ in range(run):
            chain.append(2*chain[-1])
        a,b=values[p]<<u,values[q]<<v
        assert p<j and q<j and 0<=u<=RUNS[p] and 0<=v<=RUNS[q]
        assert a in chain and b in chain
        c=a+b
        assert chain[-1]<c<2*chain[-1]
        if c.bit_length()>chain[-1].bit_length():
            rises.append(j)
        values.append(c)
        chain.append(c)
    w=[1]
    for p,q in PAIRS:
        w.append(w[p]+w[q])
    assert {u for pair in PAIRS for u in pair}==set(range(len(PAIRS)))
    assert (len(chain)-1, chain[-1].bit_length()-1, chain[-1].bit_count(), w[-1], rises)==(
        42,33,16,576,[7,11])
    return dict(pairs=PAIRS,runs=RUNS,copies=COPIES,values=values,
                length=42,level=33,small_steps=9,weight=16,formal_weight=576,
                rises=rises)


def odd_witness():
    pairs=((0,0),(1,0),(2,0),(3,3),(4,4),(5,5),(6,0),(7,7),(8,8),(9,9),(10,10))
    runs=(3,2,2,3,2,2,1,1,4,3,3)
    values=[1]
    formal=[1]
    rises=[]
    for i,((p,q),run) in enumerate(zip(pairs,runs),1):
        assert p==i-1
        peak=values[p]<<run
        assert 0<values[q]<peak
        new=peak+values[q]
        values.append(new)
        formal.append(formal[p]+formal[q])
        if peak.bit_length()!=new.bit_length():
            rises.append(i)
    length=sum(runs)+len(runs)
    level=values[-1].bit_length()-1
    assert (values[-1], length, level, length-level, values[-1].bit_count(),
            formal[-1], rises)==(276987681,37,28,9,12,528,[6,11])
    return dict(pairs=pairs,runs=runs,values=values,length=length,level=level,
                small_steps=9,weight=12,formal_weight=528,rises=rises)

def audit(db,long=False):
    derived={k:{g for g,_ in generate(k)} for k in (9,10,11)}
    for k in derived:
        assert {(g,w) for g,w in generate(k)} == set(generate_forward(k))
    assert all(all(p==i for i,(p,q) in enumerate(g)) for g in derived[10])
    with sqlite3.connect(f'{db.resolve().as_uri()}?mode=ro', uri=True) as conn:
        raw_config={ident for ident, in conn.execute('select id from configs')}
    raw={}
    for ident in raw_config:
        graph,color=ident.rsplit(':',1)
        key=tuple(tuple(pair) for pair in json.loads(graph))
        raw.setdefault(key,set()).add(int(color))
    assert set(raw)<=derived[11]
    assert all(colors<=set(range(1,10)) for colors in raw.values())
    w=witness()
    assert PAIRS in derived[11] and PAIRS not in raw
    w_odd=odd_witness()
    assert w_odd['pairs'] in derived[11] and w_odd['pairs'] not in raw
    report={
        'topologies':{k:len(v) for k,v in derived.items()},
        'raw_database_topologies':len(raw),
        'topologies_absent_from_database':len(derived[11]-raw.keys()),
        'last_rise_fixed_colored_upper_superset':9*len(derived[11]),
        'raw_database_configurations':len(raw_config),
        'pairs_absent_from_database':9*len(derived[11])-len(raw_config),
        'absent_pairs_existing_topology':9*len(raw)-len(raw_config),
        'absent_pairs_missing_topology':9*len(derived[11]-raw.keys()),
        'all_two_rises_colored_upper_superset':45*len(derived[11]),
        'realizable_witness_not_in_database':w,
        'odd_realizable_witness_not_in_database':w_odd,
    }
    if long:
        report['topologies'][12]=sum(1 for _ in generate(12))
        assert report['topologies'][12]==sum(1 for _ in generate_forward(12))
        assert report['topologies'][12]==1904504
    assert (report['topologies'][9],report['topologies'][10],report['topologies'][11],
            report['raw_database_topologies'], report['raw_database_configurations'])==(
            0,110,16055,12194,39198)
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('database',type=Path)
    p.add_argument('--long',action='store_true')
    args=p.parse_args()
    print(json.dumps(audit(args.database,args.long),sort_keys=True,indent=2))
