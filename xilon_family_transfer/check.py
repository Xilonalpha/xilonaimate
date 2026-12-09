"""Replay earlier proof trees, then check exact whole-family transfers."""
import argparse, json, sys
from pathlib import Path
from collections import Counter
from importlib.util import spec_from_file_location, module_from_spec
ROOT=Path(__file__).resolve().parents[1]
spec=spec_from_file_location('domain_check',ROOT/'xilon_gap_domains'/'check.py')
boxed=module_from_spec(spec);spec.loader.exec_module(boxed)
require=boxed.require

def polynomial(p,mapping):
    support=[Counter({0:1})]
    for i,older in enumerate(p):
        current=support[-1].copy()
        current.update({term|(1<<mapping[i]):coef for term,coef in support[older].items()})
        support.append(current)
    return support[-1]

def rule_map(p):
    return {i:frozenset(k for k in range(q+1,i) if p[k]==k)
            for i,q in enumerate(p) if q<i}

def transfer(row,known,scope):
    source=tuple(row['source'])
    target=tuple(row['target'])
    mapping=row['mapping'];n=len(target)
    require(source in known and target in scope and target not in known,'case not transferable')
    require(len(source)==n and len(mapping)==n and all(type(i) is int for i in mapping) and
            sorted(mapping)==list(range(n)),'mapping is not a bijection')
    require(all(source[:k] in known for k in range(2,n)),
            'unverified earlier source rise')
    require(polynomial(source,mapping)==polynomial(target,list(range(n))),
            'terminal polynomials differ')
    source_bounds=list(boxed.base.profiles(source))
    target_bounds=list(boxed.base.profiles(target))
    require(all(source_bounds[i]<=target_bounds[j] for i,j in enumerate(mapping)),
            'source lower domain not implied')
    # The earlier-rise argument may use a stronger domain than the
    # source's terminal tree. Always imply every full source rule.
    tr=rule_map(target)
    for i,deps in rule_map(source).items():
        j=mapping[i]; active={mapping[k] for k in deps}
        if active:
            require(j in tr and active<=tr[j],'source mixed-gap rule not implied')
    # The transfer now proves the target using its full physical gap
    # constraints. This is safe even if the source used a relaxation.
    known[target]=True
    return target

def load(base_file,boxed_files):
    sys.path.insert(0,str(ROOT/'xilon_factor_packets'))
    from binomial import replay,path_default
    import replay as packet_api
    replay(path_default())
    known={}
    for row in boxed.rows(base_file):
        if row['status']=='closed':
            require(not row.get('transfer',False) or row.get('diophantine',True),
                    'relaxed proof may not use source-prefix transfer')
            prefix,_=boxed.base.verify(row,known)
            require(prefix not in known,'duplicate base certificate')
            known[prefix]=row.get('diophantine',True)
    for path in boxed_files:
        for row in boxed.rows(path):
            if row['status']=='closed':
                prefix=boxed.verify(row,known,packet_api)
                known.setdefault(prefix,True)
    return known,packet_api

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--base',required=True,type=Path)
    a.add_argument('--boxed',required=True,action='append',type=Path)
    a.add_argument('--pending',type=Path)
    a.add_argument('--stages',action='store_true')
    a.add_argument('relabellings',type=Path)
    opts=a.parse_args()
    known,packet_api=load(opts.base,opts.boxed)
    source_set=set(known)
    graphs=list(boxed.base.generate_forward(10))
    require(len(graphs)==110 and all(p==i for g,w in graphs for i,(p,q) in enumerate(g)),
            'unexpected source scope')
    counts=Counter(tuple(q for p,q in graph[:k]) for graph,w in graphs for k in range(2,11))
    require(known.keys()<=counts.keys(),'base outside scope')
    transferred=0;direct=0
    for row in boxed.rows(opts.relabellings):
        if opts.stages and row['kind']=='boxed':
            k=boxed.verify(row['certificate'],known,packet_api)
            require(k not in known and k in counts,'staged box outside open scope')
            known[k]=True
            direct+=1
        else:
            if opts.stages:
                require(row['kind']=='transfer','bad stage')
                row=row['certificate']
            transfer(row,known,counts)
            transferred+=1
    before=sum(counts[k] for k in source_set)
    after=sum(counts[k] for k in known)
    closed=sum(all(tuple(q for p,q in graph[:k]) in known for k in range(2,11)) for graph,w in graphs)
    if opts.pending:
        pending=[dict(parents=k,coloured_multiplicity=v)
                 for k,v in sorted(counts.items(),key=lambda x:(len(x[0]),x[0])) if k not in known]
        opts.pending.write_text(json.dumps(pending,separators=(',',':'))+'\n')
    print(json.dumps(dict(prefixes=len(known),transferred_prefixes=transferred,direct_new_prefixes=direct,
                          coloured_covered=after,coloured_total=sum(counts.values()),
                          newly_covered_cases=after-before,fully_closed_topologies=closed),sort_keys=True))
