"""Audit latest-parent algebraic families without counting them as exclusions."""
import argparse,csv,json,sys
from pathlib import Path
from collections import defaultdict,Counter
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[1]
def module(name,relative):
    s=spec_from_file_location(name,ROOT/relative)
    m=module_from_spec(s);s.loader.exec_module(m);return m
sys.path.insert(0,str(ROOT/'xilon_universal_families'))
families_source=module('family_builder','xilon_universal_families/run.py')
exact=module('first_check','xilon_family_transfer/check.py')

def check_map(source,target,m):
    require=exact.require
    n=len(m)
    require(sorted(m)==list(range(n)),'no bijection')
    require(exact.polynomial(source,m)==exact.polynomial(target,list(range(n))),
            'terminal polynomials differ')
    a=exact.rule_map(source);b=exact.rule_map(target)
    expect={m[i]:{m[k] for k in deps} for i,deps in a.items()}
    require(expect==b,'mixed-gap constraints differ')
    low1=list(exact.boxed.base.profiles(source))
    low2=list(exact.boxed.base.profiles(target))
    require(all(v==low2[m[i]] for i,v in enumerate(low1)),'lower domains differ')

def audit(ledger,prior,details=None):
    excluded=set(json.loads(prior.read_text())['ids'])
    with ledger.open() as f:
        rows=[r for r in csv.DictReader(f) if r['statut']!='EXCLUS' and r['id'] not in excluded]
    groups=defaultdict(list);other=[]
    for row in rows:
        ident=row['id'];raw,col=ident.rsplit(':',1)
        shape=json.loads(raw)
        if not all(max(pair)==i for i,pair in enumerate(shape)):
            other.append(ident);continue
        p=tuple(min(pair) for pair in shape)
        s,perm=families_source.signature(p)
        groups[s].append((ident,p,perm))
    assignments=[]
    for cluster in groups.values():
        src,s,perm=cluster[0]
        for ident,p,order in cluster:
            m=[None]*len(p)
            for i,k in zip(perm,order):m[i]=k
            check_map(s,p,m)
            assignments.append(dict(id=ident,representative=src,mapping=m))
    if details:
        details.write_text(json.dumps(dict(latest=assignments,nonlatest=other),separators=(',',':'))+'\n')
    sizes=sorted((len(t) for t in groups.values()),reverse=True)
    return dict(total=len(rows),latest=len(assignments),nonlatest=len(other),families=len(sizes),
                largest_families=sizes[:15],family_size_distribution=dict(Counter(sizes)),
                phase_schedules_are_not_identified=True)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--details',type=Path)
    opt=a.parse_args()
    print(json.dumps(audit(opt.ledger,opt.prior,opt.details),sort_keys=True))
