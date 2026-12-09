"""Find admissible variable relabellings using mixed-packet signatures."""
import argparse, itertools, json, sys
from pathlib import Path
from collections import defaultdict
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'xilon_factor_packets'))
from packets import packets
sys.path.insert(0,str(root/'xilon_gap_domains'))
from check import rows
sys.path.insert(0,str(root/'xilon_one_rise'))
from produce import all_prefixes, minima, constraints

def structure(p,mixed_order):
    rank={i:k for k,i in enumerate(mixed_order)}
    bundle=sorted((tuple(sorted(rank[i] for i in m)),factors) for factors,m in packets(p))
    pure=[i for i,q in enumerate(p) if q==i]
    signatures={i:tuple(i in factors for _,factors in bundle) for i in pure}
    return tuple(m for m,_ in bundle),signatures

def match(source,target,use_dio):
    sm=[i for i,q in enumerate(source) if q<i]
    tm=[i for i,q in enumerate(target) if q<i]
    if len(sm)!=len(tm):return None
    sm_lo=minima(source);tm_lo=minima(target)
    sm_rules=constraints(source) if use_dio else {}
    tm_rules=constraints(target)
    sa,ss=structure(source,sm)
    for order in itertools.permutations(tm):
        ta,ts=structure(target,order)
        if sa!=ta or sorted(ss.values())!=sorted(ts.values()):continue
        mapping=dict(zip(sm,order))
        if any(sm_lo[i]>tm_lo[j] for i,j in mapping.items()):continue
        def compatible(i,j):
            return ss[i]==ts[j] and sm_lo[i]<=tm_lo[j] and all(
                i not in deps or j in tm_rules[mapping[s]] for s,deps in sm_rules.items())
        assigned={}
        def add(i,seen):
            for j in ts:
                if j in seen or not compatible(i,j):continue
                seen.add(j)
                if j not in assigned or add(assigned[j],seen):
                    assigned[j]=i
                    return True
            return False
        if all(add(i,set()) for i in ss):
            mapping.update({i:j for j,i in assigned.items()})
            return [mapping[i] for i in range(len(source))]
    return None

def catalog(proof_files):
    out={}
    for path in proof_files:
        for row in rows(path):
            if row['status']=='closed':
                out.setdefault(tuple(row['parents']),row.get('diophantine',True))
    return out

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--proof',nargs='+',required=True,type=Path)
    opt=a.parse_args()
    known=catalog(opt.proof)
    profiles=all_prefixes()
    for target in profiles:
        if target in known:continue
        for source in sorted(known):
            if len(target)!=len(source) or not all(source[:k] in known for k in range(2,len(source))):continue
            mapping=match(source,target,True)
            if mapping is not None:
                print(json.dumps(dict(target=target,source=source,mapping=mapping),separators=(',',':')))
                known[target]=True
                break
