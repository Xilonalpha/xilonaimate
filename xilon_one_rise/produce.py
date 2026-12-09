"""One-rise pilot with exact, unbounded star gap intervals."""
from collections import defaultdict, Counter
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_inventory_audit'))
from verify import generate

def poly(parents):
    values=[(0,)]
    for i,q in enumerate(parents):
        values.append(values[-1]+tuple(k | (1<<i) for k in values[q]))
    return values

def minima(parents):
    return tuple(int(q==i) if q==i else sum(parents[j]==j for j in range(q+1,i+1))
                 for i,q in enumerate(parents))

def constraints(parents):
    return {i:tuple(t for t in range(q+1,i) if parents[t]==t)
            for i,q in enumerate(parents) if q<i}

def symmetry(values, lower, rules, transfer):
    """Groups preserving the required polynomials."""
    polys=(set(values[-1]),) if transfer else (set(values[-1]),set(values[-2]))
    groups=[]
    for i,b in enumerate(lower):
        for g in groups:
            k=g[-1]
            if lower[k]!=b: continue
            if (i in rules or k in rules) or any((i in row)!=(k in row) for row in rules.values()):
                continue
            def swap(mask):
                return mask ^ ((1<<k)|(1<<i)) if ((mask>>k)^(mask>>i))&1 else mask
            if all(all(swap(mask) in terms for mask in terms) for terms in polys):
                g.append(i)
                break
        else:
            groups.append([i])
    return groups

def certificate(parents, budget, use_rules=True, transfer=False):
    values=poly(parents)
    j=len(parents)
    goal=1<<(j-1)
    rules=constraints(parents) if use_rules else {}
    groups=symmetry(values,minima(parents),rules,transfer)
    count=0
    stats=Counter()
    support=[sum((s>>i)&1 for s in values[j]) for i in range(j)]
    def prune(lo,free):
        denom=1<<sum(lo)
        upper=[denom]
        lower=[denom]
        for i,q in enumerate(parents):
            upper.append(upper[-1]+(upper[q]>>lo[i]))
            lower.append(lower[-1]+(0 if free>>i&1 else lower[q]>>lo[i]))
        if upper[-1]<2*denom:
            return 'no-rise'
        if lower[-2]>=2*denom:
            return 'earlier-rise'
        fixed=((1<<j)-1)^free
        fixed_exp={0:0}
        coeff=defaultdict(int)
        scale=sum(lo[i] for i in range(j) if fixed>>i&1)
        for mask in values[j]:
            x=mask&fixed
            if x not in fixed_exp:
                fixed_exp[x]=sum(lo[i] for i in range(j) if x>>i&1)
            coeff[mask&free]+=1 << (scale-fixed_exp[x])
        if sum(v.bit_count() for v in coeff.values())<=goal:
            return 'weight'
        if not free:
            raise TimeoutError('relaxation-witness')
        return None
    def branch(lo,free):
        nonlocal count
        count+=1
        if count>budget:
            raise TimeoutError('budget')
        cur=list(lo)
        for i,deps in rules.items():
            b=sum(cur[k] for k in deps)
            if b>cur[i]:
                if not free>>i&1:
                    stats['dio-empty']+=1
                    return 'dio-empty'
                cur[i]=b
        lo=tuple(cur)
        how=prune(lo,free)
        if how:
            stats[how]+=1
            return how
        # The largest potential contribution is generally the smallest
        # remaining delay; prefer a gap used by more terminal paths on ties.
        i=min((next(i for i in group if free>>i&1) for group in groups
               if any(free>>i&1 for i in group)),
              key=lambda i:(lo[i],-support[i],i))
        left=branch(lo,free & ~(1<<i))
        group=next(g for g in groups if i in g)
        more=tuple(max(v,lo[i]+1) if k in group and k>=i else v
                   for k,v in enumerate(lo))
        right=branch(more,free)
        return [i,left,right]
    try:
        tree=branch(minima(parents),(1<<j)-1)
        return {'status':'closed','count':count,'leaves':stats,'groups':groups,'diophantine':use_rules,'transfer':transfer,'tree':tree}
    except (TimeoutError,RecursionError) as e:
        return {'status':str(e),'count':count,'leaves':stats}

def all_prefixes():
    graphs=[g for g,w in generate(10)]
    assert len(graphs)==110 and all(p==i for g in graphs for i,(p,q) in enumerate(g))
    return sorted({tuple(q for p,q in g[:k]) for g in graphs for k in range(2,11)},key=lambda a:(len(a),a))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--budget',type=int,default=2000)
    p.add_argument('--size',type=int,default=0)
    p.add_argument('--independent-gaps',action='store_true')
    p.add_argument('--transfer',action='store_true')
    args=p.parse_args()
    proven=set()
    for parents in all_prefixes():
        if args.size and len(parents)!=args.size: continue
        transfer=(args.transfer and bool(parents[2:]) and
                  all(parents[:k] in proven for k in range(2,len(parents))))
        result=certificate(parents,args.budget,not args.independent_gaps,transfer)
        if result['status']=='closed':
            proven.add(parents)
        print(json.dumps({'parents':parents,**result},separators=(',',':')),flush=True)
