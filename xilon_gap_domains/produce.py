"""Interval convergence for one-rise proof boxes. Floating point is never used."""
import argparse, json, sys, gzip
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_one_rise'))
from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location('upstream',Path(__file__).resolve().parents[1]/'xilon_one_rise'/'produce.py')
upstream=module_from_spec(spec); spec.loader.exec_module(upstream)
all_prefixes,poly,minima,constraints,symmetry=(getattr(upstream,k) for k in ('all_prefixes','poly','minima','constraints','symmetry'))

def floor_log2_ratio(a,b):
    e=a.bit_length()-b.bit_length()
    too_large = a < (b << e) if e >= 0 else (a << -e) < b
    if too_large:
        e-=1
    return e

def box_values(p,bounds,n):
    # Exponent denominator is global; values and sensitivity coefficients are exact integers.
    scale=sum(v for v in bounds if v is not None)
    root=1<<scale
    v=[root]
    for i in range(n):
        d=bounds[i]
        v.append(v[-1]+(v[p[i]]>>d if d is not None else 0))
    return v,root

def affine(p,bounds,n,i):
    v,base=box_values(p,bounds,n)
    # Change variable i from its present multiplier to 1; downstream steps
    # are still linear in this one variable.
    delta=[0]*(i+1)+[v[p[i]]]
    for k in range(i+1,n):
        d=bounds[k]
        delta.append(delta[-1]+(delta[p[k]]>>d if d is not None else 0))
    s=delta[-1]
    d=bounds[i]
    return v[-1]-(s>>d if d is not None else 0),s,base

def certificate(p,budget,transfer):
    j=len(p); masks=poly(p)[-1]; lower=minima(p); rules=constraints(p)
    g=symmetry(poly(p),lower,rules,transfer)
    group={i:r for r in g for i in r}
    calls=0
    types=Counter()
    def leaf(s):
        types[s]+=1
        return s
    def visit(lo,hi):
        nonlocal calls
        calls+=1
        if calls>budget:
            raise TimeoutError('budget')
        log=[]
        def update(i,k,side,reason):
            if side=='lo':
                if k<=lo[i]: return False
                lo[i]=k
            else:
                if hi[i] is not None and k>=hi[i]: return False
                hi[i]=k
            log.append([reason,i,k])
            return True

        while True:
            changed=False
            if any(u is not None and u<l for l,u in zip(lo,hi)):
                body=leaf('empty')
                break
            v,base=box_values(p,lo,j)
            if v[-1]<2*base:
                body=leaf('no-rise')
                break
            v,base=box_values(p,hi,j-1)
            if v[-1]>=2*base:
                body=leaf('earlier-rise')
                break
            for i,deps in rules.items():
                changed|=update(i,sum(lo[k] for k in deps),'lo','dio-lo')
                if hi[i] is not None:
                    for k in deps:
                        b=hi[i]-sum(lo[t] for t in deps if t!=k)
                        changed|=update(k,b,'hi','dio-hi')
            for r in g:
                for a,b in zip(r,r[1:]):
                    changed|=update(b,lo[a],'lo','sort-lo')
                    if hi[b] is not None:
                        changed|=update(a,hi[b],'hi','sort-hi')
            if changed:
                continue
            for i in range(j):
                if lo[i]==hi[i]: continue
                a,b,z=affine(p,lo,j,i)
                if a<2*z:
                    k=floor_log2_ratio(b,2*z-a)
                    changed|=update(i,k,'hi','end-hi')
                if i<j-1:
                    a,b,z=affine(p,hi,j-1,i)
                    if a<2*z:
                        k=floor_log2_ratio(b,2*z-a)+1
                        changed|=update(i,k,'lo','early-lo')
            if changed: continue
            fixed=sum((1<<i) for i in range(j) if lo[i]==hi[i])
            scale=sum(lo[i] for i in range(j) if lo[i]==hi[i])
            part={0:0}; coeff=defaultdict(int)
            for m in masks:
                f=m&fixed
                if f not in part:
                    part[f]=sum(lo[i] for i in range(j) if f>>i&1)
                coeff[m^f]+=1<<(scale-part[f])
            tokens=sum(v.bit_count() for v in coeff.values())
            weight_cap=1<<(j-1)
            if tokens<=weight_cap:
                body=leaf('weight');break
            # A leading bit at or above 2 must be assembled from more
            # than 'tokens-weight_cap' input tokens if even that many of
            # the largest optimistic individual tokens do not reach 2.
            needed=tokens-weight_cap
            bins=Counter()
            normalizer=sum(lo)
            for m,c in coeff.items():
                free_gap=sum(lo[i] for i in range(j) if m>>i&1)
                shift=normalizer-scale-free_gap
                while c:
                    bit=c & -c;c-=bit
                    bins[shift+bit.bit_length()-1]+=1
            ceiling=2<<normalizer
            best=0
            remaining=needed
            for z in sorted(bins,reverse=True):
                count=min(remaining,bins[z]);best+=count<<z;remaining-=count
                if best>=ceiling or remaining==0:break
            if best<ceiling:
                body=leaf('transport');break
            unset=[i for i in range(j) if hi[i]!=lo[i]]
            if not unset:
                raise TimeoutError('unresolved-relaxation-point')
            i=min(unset,key=lambda i:(hi[i]-lo[i] if hi[i] is not None else 1000, lo[i], i))
            pivot=lo[i] if hi[i] is None else (lo[i]+hi[i])//2
            hi1=hi[:];hi1[i]=pivot
            lo2=lo[:];lo2[i]=pivot+1
            body=['split',i,pivot,visit(lo[:],hi1),visit(lo2,hi[:])]
            types['split']+=1
            break
        return [log,body]

    try:
        proof=visit(list(lower),[None]*j)
        return dict(parents=p,status='closed',nodes=calls,types=dict(types),
                    groups=g,transfer=transfer,proof=proof)
    except (TimeoutError,RecursionError) as err:
        return dict(parents=p,status=str(err),nodes=calls)

def load_prior(file):
    with (gzip.open(file,'rt') if str(file).endswith('.gz') else open(file)) as handle:
        return {tuple(row['parents']) for row in map(json.loads,handle) if row['status']=='closed'}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--base',required=True,type=Path)
    a.add_argument('--budget',type=int,default=3000)
    args=a.parse_args()
    prior=load_prior(args.base)
    for p in all_prefixes():
        if p in prior: continue
        transfer=all(p[:k] in prior for k in range(2,len(p)))
        r=certificate(p,args.budget,transfer)
        if r['status']=='closed': prior.add(p)
        print(json.dumps(r,separators=(',',':')),flush=True)
