"""Independent checker: no LP, solver, external theorem or cutoff."""
import argparse, json, sys
from pathlib import Path
from collections import Counter, defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_inventory_audit'))
from verify import generate_forward

def require(test, detail):
    if not test:
        raise ValueError(detail)

def profiles(parts):
    for i, q in enumerate(parts):
        if q == i:
            yield 1
        else:
            yield sum(parts[k]==k for k in range(q+1,i+1))

def fixed_mass(parents, gaps, fixed, max_case):
    # All dyadic values share denominator 2^sum(gaps). No path-list
    # expansion in the sign test (unlike the generator).
    denom=1<<sum(gaps)
    values=[denom]
    for i,q in enumerate(parents):
        scaled=values[q]>>gaps[i] if max_case or i in fixed else 0
        if max_case or i in fixed:
            require((scaled<<gaps[i])==values[q], 'inexact scaling')
        values.append(values[-1]+scaled)
    return values,denom

def weight_bound(parents,gaps,fixed):
    # Propagate coefficients directly, indexed by the set of symbolic
    # variables. Whole missing-variable shifts can overlap but cannot
    # increase the digit sum above the sum of coefficient digit sums.
    levels=[{frozenset():1<<sum(gaps[i] for i in fixed)}]
    for i,q in enumerate(parents):
        total=defaultdict(int,levels[-1])
        for variables,value in levels[q].items():
            if i in fixed:
                out=value>>gaps[i]
                require((out<<gaps[i])==value, 'inexact coefficient scaling')
                total[variables]+=out
            else:
                total[variables|{i}]+=value
        levels.append(total)
    return sum(c.bit_count() for c in levels[-1].values())

def verify(entry, prior):
    parents=tuple(entry['parents'])
    n=len(parents)
    require(2<=n<=10 and all(type(q) is int and 0<=q<=i for i,q in enumerate(parents)),
            'invalid prefix')
    transfer=entry.get('transfer',False)
    require(type(transfer) is bool, 'invalid transfer mode')
    if transfer:
        require(all(parents[:k] in prior for k in range(2,n)),
                'missing required shorter-prefix proofs')
    groups=entry['groups']
    require(sorted(i for g in groups for i in g)==list(range(n)) and
            all(g and g==sorted(set(g)) for g in groups),'invalid symmetry partition')
    lower=tuple(profiles(parents))
    rules=[(i,frozenset(k for k,r in enumerate(parents) if k==r and q<k<i))
           for i,q in enumerate(parents) if q<i]
    if entry.get('diophantine',True) is False:
        rules=[]
    polys=[{frozenset()}]
    for i,q in enumerate(parents):
        polys.append(polys[-1] | {s|{i} for s in polys[q]})
    for g in groups:
        for i,k in zip(g,g[1:]):
            require(lower[i]==lower[k],'nonidentical lower bounds')
            require(all(i!=a and k!=a and (i in deps)==(k in deps) for a,deps in rules),
                    'not an invariant Diophantine exchange')
            for poly in (polys[-1:] if transfer else polys[-2:]):
                swapped={frozenset(k if x==i else i if x==k else x for x in s) for s in poly}
                require(swapped==poly,'not an invariant exchange')

    stats=Counter()
    def visit(tree,lo,fixed):
        adjusted=list(lo)
        for k,deps in rules:
            lower_k=sum(lo[x] for x in deps)
            if k in fixed and adjusted[k]<lower_k:
                require(tree=='dio-empty','missing Diophantine leaf')
                stats[tree]+=1
                return
            adjusted[k]=max(adjusted[k],lower_k)
        lo=tuple(adjusted)
        if tree=='no-rise':
            v,d=fixed_mass(parents,lo,fixed,True)
            require(v[-1]<2*d,'claimed rise contradicts no upper bound')
        elif tree=='earlier-rise':
            v,d=fixed_mass(parents[:-1],lo[:-1],fixed,False)
            require(v[-1]>=2*d,'not an earlier rise')
        elif tree=='weight':
            require(weight_bound(parents,lo,fixed)<=1<<(n-1),'not a weight obstruction')
        elif isinstance(tree,list) and len(tree)==3:
            i,left,right=tree
            require(type(i) is int and 0<=i<n and i not in fixed,'invalid split')
            group=next(g for g in groups if i in g)
            require(all(k in fixed for k in group if k<i),'ordering not witnessed')
            stats['split']+=1
            visit(left,lo,fixed|{i})
            right_bounds=list(lo)
            for k in group:
                if k>=i:
                    right_bounds[k]=max(lo[k],lo[i]+1)
            visit(right,tuple(right_bounds),fixed)
            return
        else:
            raise ValueError('invalid certificate leaf')
        stats[tree]+=1
    visit(entry['tree'],lower,frozenset())
    require(sum(stats.values())==entry['count'] and
            dict((k,v) for k,v in stats.items() if k!='split')==entry['leaves'],
            'inconsistent receipt')
    return parents,stats

def verify_file(path):
    proven={}
    stats=Counter()
    for line in path.read_text().splitlines():
        row=json.loads(line)
        if row['status']=='closed':
            prefix,count=verify(row,proven)
            require(prefix not in proven,'duplicate certified prefix')
            proven[prefix]=count
            stats.update(count)
    # Independent ordered live generation of every potentially relevant
    # topology at ten operations (the producer uses reverse generation).
    candidates=list(generate_forward(10))
    require(len(candidates)==110 and all(p==i for g,w in candidates for i,(p,q) in enumerate(g)),
            'unexpected ten-operation scope')
    prefixes={tuple(q for p,q in graph[:k]) for graph,w in candidates for k in range(2,11)}
    require(proven.keys()<=prefixes,'certificate out of scope')
    covered=sum(tuple(q for p,q in graph[:k]) in proven for graph,w in candidates for k in range(2,11))
    return {'prefixes_covered':len(proven),'prefixes_total':len(prefixes),
            'coloured_cases_covered':covered,'coloured_cases_total':9*len(candidates),
            'leaf_stats':dict(stats)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('certificates',type=Path)
    args=p.parse_args()
    print(json.dumps(verify_file(args.certificates),sort_keys=True))
