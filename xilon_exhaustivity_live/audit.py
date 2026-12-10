"""Complete eleven-operation colour audit; unchanged historic inputs."""
import argparse
from collections import Counter
import hashlib
from contextlib import nullcontext
from itertools import combinations
import json
from pathlib import Path
import sqlite3
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_inventory_audit'))
from verify import generate, generate_forward


def scan(g,J,extra_toll=False):
    # v labels are reduced bases; a rise is indexed from 1.
    levels=[0]; w=[1]; phase=False
    for i,(p,q) in enumerate(g):
        rising=i+1 in J
        level=levels[-1]
        # Actual major is peak of block p. Its level is L_p+d_p.
        # For a rise, major level must equal the preceding peak level.
        if rising and p<i and levels[p]<level:
            # When a block is passed and then read non-current, there
            # were no doublings in any intermediate or current block.
            # d_p itself remains possible, so use L_(p+1) if p<i.
            if levels[p+1]>levels[p] and levels[p+1]==level:
                # A rise at p+1 is an immediate strict separation.
                phase=True
            elif levels[p+1]<level:
                phase=True
        levels.append(level+int(rising))
        dmin=max(0,level-levels[q+1]+int(q+1 in J)) if q<i else 0
        if extra_toll:
            dmin+=sum(g[b]==(b,b) for b in range(q+1,i+1))
        cap=w[p]+w[q]-(1+dmin if rising else 0)
        if i+1>=min(J):
            # Exactly one rise needed for this proof through the first rise;
            # its cap then propagates by subadditivity from earlier vertices.
            cap=min(cap,1<<i)
        w.append(cap)
    return ('phase' if phase else 'weight' if w[-1]<=512 else 'open'),w[-1]


def checked(g,J,extra_toll=False):
    # Different computation of the two rules: count rises between
    # source peaks and current base, and substitute bounds as a DAG.
    for i in J:
        p,_=g[i-1]
        if any(p<h<i for h in J):
            return 'phase'
    W={0:1}
    for v,(p,q) in enumerate(g,1):
        toll=sum(q<h<v for h in J)+1 if v in J else 0
        if extra_toll and v in J:
            toll+=sum(g[b]==(b,b) for b in range(q+1,v))
        W[v]=min(W[p]+W[q]-toll,2**(v-int(min(J)<=v)))
    return 'weight' if W[len(g)]<=512 else 'open'


def audit(db, manifest=None, extra_toll=False):
    ann=dict(generate(11))
    if ann!=dict(generate_forward(11)):
        raise ValueError('topology enumerations differ')
    with sqlite3.connect(f'{db.resolve().as_uri()}?mode=ro', uri=True) as conn:
        raw=set()
        for ident, in conn.execute('select id from configs'):
            graph,color=ident.rsplit(':',1)
            raw.add((tuple(map(tuple,json.loads(graph))),(int(color)+1,11)))
    count=Counter(); totals=Counter(); missing=hashlib.sha256(); upper=Counter(); rise=Counter()
    for g in sorted(ann):
        dom=any(p1>=p2 and q1>q2 for idx,(p2,q2) in enumerate(g) for p1,q1 in g[:idx])
        alt=all(max((q for p,q in g[:idx] if p>=pp),default=-1)<=qq for idx,(pp,qq) in enumerate(g))
        if dom==alt: raise ValueError('block order predicates differ')
        for J in combinations(range(2,12),2):
            category='historic' if (g,J) in raw else 'omitted-last' if J[-1]==11 else 'omitted-early'
            totals[category]+=1
            r,w=scan(g,J,extra_toll)
            if r!=checked(g,J,extra_toll): raise ValueError((g,J,r,w,checked(g,J,extra_toll)))
            cause='order' if dom else r
            count[(category,cause)]+=1
            if cause=='open' and category!='historic':
                line=(json.dumps([g,J],separators=(',',':'))+'\n').encode()
                missing.update(line)
                if manifest is not None: manifest.write(line)
                rise[J]+=1
                upper[w]+=1
    if sum(totals.values())!=45*len(ann) or totals['historic']!=len(raw):
        raise ValueError('scope mismatch')
    return dict(schema='xilon.inventory.colors.v2' if extra_toll else 'xilon.inventory.colors.v1',operations=11,topologies=len(ann),
        source_sha256=hashlib.sha256(db.read_bytes()).hexdigest(),
        source_totals=dict(totals),classifications={c:{s:count[c,s] for s in ('order','phase','weight','open')} for c in sorted(totals)},
        omitted_open_sha256=missing.hexdigest(),
        omitted_open_by_rises={f'{a},{b}':n for (a,b),n in sorted(rise.items())},omitted_open_upper_histogram=dict(sorted(upper.items())))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('db',type=Path)
    p.add_argument('--omitted-manifest',type=Path,help='Write omitted open cells as canonical JSONL to a new file')
    p.add_argument('--extra-toll',action='store_true',help='Include certified mandatory doublings in minor-gap bounds')
    a=p.parse_args()
    with (a.omitted_manifest.open('xb') if a.omitted_manifest is not None else nullcontext()) as m:
        print(json.dumps(audit(a.db,m,a.extra_toll),sort_keys=True,indent=2))
