"""Audit where phase-free terminal certificates apply outside the register."""
import argparse,json,sqlite3,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[1]
# Exported kernels; these compare exact polynomials and integer gap rules.
sys.path.insert(0,str(ROOT/'xilon_mass_sweep'))
from inventory import check_map, families_source
sys.path.insert(0,str(ROOT/'xilon_inventory_audit'))
from verify import generate, generate_forward

def audit(receipts,database):
    endpoints={}
    for path in receipts:
        data=json.loads(path.read_text())
        for row in data['families']:
            p=tuple(row['parents'])
            if len(p)!=11:raise ValueError('not an eleven-operation source')
            sig,mapping=families_source.signature(p)
            endpoints.setdefault(sig,(p,mapping))
    full={g for g,v in generate_forward(11)}
    if full!={g for g,v in generate(11)} or len(full)!=16055:
        raise ValueError('independent enumeration disagrees')
    with sqlite3.connect(f'{database.resolve().as_uri()}?mode=ro', uri=True) as conn:
        raw={tuple(tuple(t) for t in json.loads(ident.rsplit(':',1)[0]))
             for ident, in conn.execute('select id from configs')}
    if not raw<=full or len(raw)!=12194:raise ValueError('unexpected raw seed')
    count=Counter(); covered=Counter()
    for g in full:
        if not all(p==i for i,(p,q) in enumerate(g)):continue
        origin='within_raw_seed' if g in raw else 'outside_raw_seed'
        count[origin]+=1
        p=tuple(q for _,q in g)
        s,perm=families_source.signature(p)
        if s not in endpoints:continue
        source,mode=endpoints[s]
        mapping=[None]*11
        for i,k in zip(mode,perm):mapping[i]=k
        check_map(source,p,mapping)
        covered[origin]+=1
    return dict(raw_topologies=len(raw),formal_topologies=len(full),
                latest_topologies=sum(count.values()),latest_by_origin=dict(count),
                nonlatest_topologies=len(full)-sum(count.values()),
                universal_sources=len(endpoints),covered_latest=sum(covered.values()),
                covered_latest_by_origin=dict(covered),
                latest_not_covered=sum(count.values())-sum(covered.values()),
                raw_colours_per_topology=45,no_claim_about_realizability=True)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--database',type=Path,required=True)
    a.add_argument('receipts',nargs='+',type=Path)
    opts=a.parse_args()
    print(json.dumps(audit(opts.receipts,opts.database),sort_keys=True))
