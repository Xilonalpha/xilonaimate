"""Replay the boxed one-rise certificates without importing their generator."""
import argparse, gzip, json, sys
from pathlib import Path
from collections import Counter
from fractions import Fraction
from importlib.util import spec_from_file_location, module_from_spec
lib=Path(__file__).resolve().parents[1]/'xilon_one_rise'/'check.py'
spec=spec_from_file_location('upstream_check',lib)
base=module_from_spec(spec);spec.loader.exec_module(base)
require=base.require

def mass(p,limits,n):
    v=[Fraction(1)]
    for i in range(n):
        exponent=limits[i]
        value=Fraction(0) if exponent is None else v[p[i]]/(1<<exponent)
        v.append(v[-1]+value)
    return v[-1]

def forced_pair_lower(duplicates):
    return (duplicates+1)//2

def verify(row,confirmed,packet_api=None):
    p=tuple(row['parents']);n=len(p)
    require(2<=n<=10 and all(type(q) is int and 0<=q<=i for i,q in enumerate(p)),'bad parents')
    transfer=row['transfer']
    require(type(transfer) is bool and
            (not transfer or all(p[:k] in confirmed for k in range(2,n))), 'unproved transfer')
    groups=row['groups']; lower=tuple(base.profiles(p))
    require(sorted(x for g in groups for x in g)==list(range(n)) and
            all(g and g==sorted(set(g)) for g in groups),'bad groups')
    polynomials=[{frozenset()}]
    for i,q in enumerate(p):
        polynomials.append(polynomials[-1]|{s|{i} for s in polynomials[q]})
    rules={i:{k for k,r in enumerate(p) if q<k<i and r==k}
           for i,q in enumerate(p) if q<i}
    guarded=row.get('guards',False)
    require(type(guarded) is bool,'bad guard mode')
    zero=row.get('zero',[]);strict=row.get('strict',[])
    require(guarded or (not zero and not strict),'unexpected factor guards')
    if guarded: rules={i:deps for i,deps in rules.items() if deps}
    def factor(i,k,kind):
        require(type(i) is int and type(k) is int and 0<=i<n and 0<=k<n and i!=k,
                'bad factor variables')
        ik=frozenset({i,k})
        reduced={s for s in polynomials[-1] if not (s&ik)}
        choices={frozenset(),frozenset({i}),frozenset({k})}
        if kind=='product':choices.add(ik)
        else:require(kind=='ternary','unknown factor type')
        require({a|b for a in reduced for b in choices}==polynomials[-1],
                'factor not in terminal polynomial')
        cap=3 if kind=='product' else 2
        require(cap*len(reduced)<=1<<(n-1),'factor does not close')
    lower=list(lower)
    for i,k in zero:
        factor(i,k,'ternary')
        require(lower[i]==0,'zero already absent')
        lower[i]=1
    before={};after={}
    for g in groups:
        for i,k in zip(g,g[1:]):
            before[k]=i;after[i]=k
            require(lower[i]==lower[k] and
                    all(i!=j and k!=j and (i in deps)==(k in deps) for j,deps in rules.items()),
                    'bad swap constraints')
            for poly in polynomials[-(1 if transfer else 2):]:
                swap={frozenset(k if x==i else i if x==k else x for x in s) for s in poly}
                require(swap==poly,'bad swap polynomial')
    separation=set()
    for i,k,kind in strict:
        factor(i,k,kind)
        require(before.get(k)==i and (i,k) not in separation,'strict gap lacks checked order')
        separation.add((i,k))
    receipt=Counter()
    factor_decomposition=None

    def visit(node,lo,hi):
        nonlocal factor_decomposition
        log,body=node
        for reason,i,k in log:
            require(type(i) is int and 0<=i<n and type(k) is int,'invalid cut')
            if reason=='dio-lo':
                require(i in rules and k<=sum(lo[a] for a in rules[i]),'invalid dio lower bound')
            elif reason=='dio-hi':
                require(any(i in dependencies and hi[j] is not None and
                            k>=hi[j]-sum(lo[t] for t in dependencies if t!=i)
                            for j,dependencies in rules.items()),'invalid dio upper bound')
            elif reason=='sort-lo':
                require(i in before and k<=lo[before[i]]+int((before[i],i) in separation),'invalid sort lower bound')
            elif reason=='sort-hi':
                require(i in after and hi[after[i]] is not None and k>=hi[after[i]]-int((i,after[i]) in separation),'invalid sort upper bound')
            elif reason=='end-hi':
                require(k>=-1,'invalid exponent')
                tested=lo[:];tested[i]=k+1
                require(mass(p,tested,n)<2,'invalid terminal upper bound')
            elif reason=='early-lo':
                require(k>=1 and i<n-1,'invalid exponent or index')
                tested=hi[:];tested[i]=k-1
                # Negative exponents in an already empty box do not require arithmetic.
                require(all(g is None or g>=0 for g in tested),'invalid upper domain')
                require(mass(p,tested,n-1)>=2,'invalid earlier lower bound')
            else:
                raise ValueError('unknown cut')
            if reason.endswith('-lo'):
                require(k>lo[i],'nonpropagating lower bound')
                lo[i]=k
            else:
                require(hi[i] is None or k<hi[i],'nonpropagating upper bound')
                hi[i]=k
        if body=='empty':
            require(any(a is not None and a<b for a,b in zip(hi,lo)),'box not empty')
        elif body=='no-rise':
            require(mass(p,lo,n)<2,'invalid upper mass')
        elif body=='earlier-rise':
            require(mass(p,hi,n-1)>=2,'invalid earlier lower mass')
        elif body=='weight':
            fixed={i for i in range(n) if lo[i]==hi[i]}
            require(base.weight_bound(p,lo,fixed)<=1<<(n-1),'invalid weight')
        elif body=='product':
            require(packet_api is not None,'missing replay of project binomial theorem')
            if factor_decomposition is None:
                factor_decomposition=packet_api.verified_packets(polynomials[-1],p)
            require(packet_api.bound(factor_decomposition,lo,hi)<=1<<(n-1),'invalid packet bound')
        elif body=='occupancy':
            fixed={i for i in range(n) if lo[i]==hi[i]}
            levels=[{frozenset():Fraction(1)}]
            for i,q in enumerate(p):
                total=dict(levels[-1])
                for variables,c in levels[q].items():
                    if i in fixed: c /= 1<<lo[i]
                    else: variables=variables|{i}
                    total[variables]=total.get(variables,Fraction(0))+c
                levels.append(total)
            atoms=0; intervals=[]
            for variables,c in levels[-1].items():
                num=c.numerator
                atoms+=num.bit_count()
                if any(hi[i] is None for i in variables):continue
                earliest=sum(hi[i] for i in variables)
                latest=sum(lo[i] for i in variables)
                d=c.denominator.bit_length()-1
                while num:
                    b=num&-num;num-=b
                    e=b.bit_length()-1-d
                    intervals.append((e-earliest,e-latest))
            # Independent maximum bipartite matching on token-position
            # edges (the producer uses an earliest-deadline greedy).
            assigned={}
            def extend(i,seen):
                left,right=intervals[i]
                for x in range(left,right+1):
                    if x in seen:continue
                    seen.add(x)
                    if x not in assigned or extend(assigned[x],seen):
                        assigned[x]=i
                        return True
                return False
            matches=sum(extend(i,set()) for i in range(len(intervals)))
            require(atoms-forced_pair_lower(len(intervals)-matches)<=1<<(n-1),'invalid occupancy loss')
        elif body=='transport':
            # Reconstruct dyadic coefficients without mask lists from the
            # generator. Extract actual bits, then shift each free variable
            # to its certified lower endpoint for an optimistic upper mass.
            fixed={i for i in range(n) if lo[i]==hi[i]}
            states=[{frozenset():Fraction(1)}]
            for i,q in enumerate(p):
                total=dict(states[-1])
                for variables,c in states[q].items():
                    if i in fixed:
                        c /= 1<<lo[i]
                    else:
                        variables=variables|{i}
                    total[variables]=total.get(variables,Fraction(0))+c
                states.append(total)
            atoms=[]
            for variables,c in states[-1].items():
                num=c.numerator
                denom=c.denominator<<sum(lo[i] for i in variables)
                while num:
                    b=num&-num;num-=b
                    atoms.append(Fraction(b,denom))
            requirement=len(atoms)-(1<<(n-1))
            require(requirement>0 and sum(sorted(atoms,reverse=True)[:requirement])<2,
                    'invalid guaranteed carry count')
        elif isinstance(body,list) and len(body)==2 and body[0] in ('bands','band-transport'):
            kind,blocks=body
            fixed={i for i in range(n) if lo[i]==hi[i]}
            levels=[{frozenset():Fraction(1)}]
            for i,q in enumerate(p):
                total=dict(levels[-1])
                for variables,c in levels[q].items():
                    if i in fixed:c/=1<<lo[i]
                    else:variables=variables|{i}
                    total[variables]=total.get(variables,Fraction(0))+c
                levels.append(total)
            atoms={}
            for variables,c in levels[-1].items():
                tail=sum(1<<i for i in variables if hi[i] is None)
                finite=[i for i in variables if hi[i] is not None]
                low=sum(hi[i] for i in finite)
                high=sum(lo[i] for i in finite)
                denom=c.denominator.bit_length()-1
                bits=[k for k in range(c.numerator.bit_length()) if (c.numerator>>k)&1]
                atoms.setdefault(tail,[]).extend((k-denom-low,k-denom-high) for k in bits)
            allowed=set(atoms)
            previous={}
            upper=[]
            for tail,left,right in sorted(blocks):
                require(type(tail) is int and tail in allowed and
                        type(left) is int and type(right) is int and left<=right,
                        'bad band')
                require(tail not in previous or previous[tail]<left,'overlapping bands')
                previous[tail]=right
                take=[b for a,b in atoms[tail] if left<=a and b<=right]
                require(bool(take),'empty band')
                atoms[tail]=[(a,b) for a,b in atoms[tail] if not (left<=a and b<=right)]
                z=sum(1<<(b-left) for b in take)
                cap=(z+1).bit_length()-1
                shift=sum(lo[i] for i in range(n) if (tail>>i)&1)
                high=left+z.bit_length()-1-shift
                upper.extend(high-k for k in range(cap))
            for tail,rest in atoms.items():
                shift=sum(lo[i] for i in range(n) if (tail>>i)&1)
                upper.extend(b-shift for a,b in rest)
            limit=1<<(n-1)
            if kind=='bands':
                require(len(upper)<=limit,'invalid band weight')
            else:
                extra=len(upper)-limit
                require(extra>0,'unnecessary band transport')
                def bit(a):
                    return Fraction(1<<a) if a>=0 else Fraction(1,1<<-a)
                require(sum(bit(a) for a in sorted(upper,reverse=True)[:extra])<2,
                        'invalid post-band transport')
            receipt[kind]+=1
            return
        elif isinstance(body,list) and len(body)==5 and body[0]=='split':
            _,i,k,left,right=body
            require(type(i) is int and type(k) is int and 0<=i<n and
                    lo[i]<=k and (hi[i] is None or k<hi[i]),'invalid covering split')
            receipt['split']+=1
            L=lo[:];L[i]=k+1
            H=hi[:];H[i]=k
            visit(left,lo[:],H)
            visit(right,L,hi[:])
            return
        else:
            raise ValueError('bad leaf')
        receipt[body]+=1

    visit(row['proof'],list(lower),[None]*n)
    require(dict(receipt)==row['types'] and sum(receipt.values())==row['nodes'],'bad receipt')
    return p

def rows(path):
    with (gzip.open(path,'rt') if str(path).endswith('.gz') else path.open()) as f:
        yield from map(json.loads,f)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',required=True,type=Path)
    p.add_argument('boxed',type=Path)
    p.add_argument('--pending',type=Path)
    p.add_argument('--prior-boxed',type=Path,action='append',default=[])
    p.add_argument('--packets',action='store_true')
    args=p.parse_args()
    packet_api=None
    if args.packets:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_factor_packets'))
        from binomial import replay, path_default
        import replay as packet_api
        replay(path_default())
    proven={}
    for row in rows(args.base):
        if row['status']=='closed':
            prefix,stats=base.verify(row,proven)
            require(prefix not in proven,'duplicate base certificate')
            proven[prefix]=stats
    initial=set(proven)
    prior_boxed=set(proven)
    for path in [*args.prior_boxed,args.boxed]:
        for row in rows(path):
            if row['status']=='closed':
                k=verify(row,proven,packet_api)
                if k not in proven: proven[k]=True
        if path!=args.boxed:prior_boxed=set(proven)
    g=list(base.generate_forward(10))
    candidates=[tuple(q for p,q in graph[:k]) for graph,w in g for k in range(2,11)]
    require(proven.keys()<=set(candidates),'prefix outside scope')
    counts=Counter(p for p in candidates)
    if args.pending is not None:
        pending=Counter(p for p in candidates if p not in proven)
        detail=[dict(parents=k, coloured_multiplicity=v)
                for k,v in sorted(pending.items(),key=lambda x:(len(x[0]),x[0]))]
        args.pending.write_text(json.dumps(detail,sort_keys=True,separators=(',',':'))+'\n')
    print(json.dumps(dict(prefixes=len(proven),boxed_prefixes=len(set(proven)-initial),
                          newly_covered=sum(counts[k] for k in set(proven)-initial),
                          newly_covered_over_prior=sum(counts[k] for k in set(proven)-prior_boxed),
                          coloured_covered=sum(counts[k] for k in proven),
                          coloured_total=len(candidates),
                          fully_closed_topologies=sum(all(tuple(q for p,q in graph[:k]) in proven
                                                         for k in range(2,11)) for graph,w in g)),
                     sort_keys=True))

if __name__=='__main__':
    main()
