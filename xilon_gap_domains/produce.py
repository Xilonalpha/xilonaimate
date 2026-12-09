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

def certificate(p,budget,transfer,packet_bound=None,collision_first=False,band_finder=None,guards=None):
    j=len(p); masks=poly(p)[-1]; lower=minima(p); rules=constraints(p)
    zero=[];strict=[]
    if guards is None:
        g=symmetry(poly(p),lower,rules,transfer)
    else:
        lower,rules,g,zero,strict=guards(poly(p),lower,rules,transfer,symmetry)
    separation={(a,b) for a,b,_ in strict}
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
                    delta=int((a,b) in separation)
                    changed|=update(b,lo[a]+delta,'lo','sort-lo')
                    if hi[b] is not None:
                        changed|=update(a,hi[b]-delta,'hi','sort-hi')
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
            if packet_bound is not None and packet_bound(lo,hi)<=1<<(j-1):
                body=leaf('product');break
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
            if band_finder is not None:
                bands=band_finder(coeff,lo,hi,scale,needed)
                if bands is not None:
                    kind,partition=bands
                    types[kind]+=1
                    body=[kind,partition];break
            if collision_first:
                # Match all bounded token-position intervals to distinct
                # exponents. A failed match forces at least one initial
                # duplicate; at least half the total can be disjointly paired.
                intervals=[]
                for m,c in coeff.items():
                    variables=[i for i in range(j) if m>>i&1]
                    if any(hi[i] is None for i in variables): continue
                    a=sum(hi[i] for i in variables)
                    b=sum(lo[i] for i in variables)
                    while c:
                        bit=c&-c;c-=bit
                        e=bit.bit_length()-1
                        intervals.append((e-b,e-a))
                if len(intervals)>=needed:
                    used=set();lost=0
                    for right,left in sorted(intervals):
                        while left in used:left+=1
                        if left>right:
                            lost+=1
                            if lost>=2*needed-1:break
                        else:used.add(left)
                    if lost>=2*needed-1:
                        body=leaf('occupancy');break
            unset=[i for i in range(j) if hi[i]!=lo[i]]
            if not unset:
                raise TimeoutError('unresolved-relaxation-point')
            def priority(i):
                width=hi[i]-lo[i] if hi[i] is not None else 1000
                if not collision_first:
                    return (width,lo[i],i)
                bit=1<<i
                lost=0
                for m,b in coeff.items():
                    if not m&bit: continue
                    a=coeff.get(m^bit,0)
                    if a:
                        lost+=a.bit_count()+b.bit_count()-((a<<lo[i])+b).bit_count()
                return (-lost,width,lo[i],i)
            i=min(unset,key=priority)
            pivot=lo[i] if (hi[i] is None or collision_first) else (lo[i]+hi[i])//2
            hi1=hi[:];hi1[i]=pivot
            lo2=lo[:];lo2[i]=pivot+1
            body=['split',i,pivot,visit(lo[:],hi1),visit(lo2,hi[:])]
            types['split']+=1
            break
        return [log,body]

    try:
        proof=visit(list(lower),[None]*j)
        return dict(parents=p,status='closed',nodes=calls,types=dict(types),
                    groups=g,transfer=transfer,proof=proof,zero=zero,strict=strict,guards=guards is not None)
    except (TimeoutError,RecursionError) as err:
        return dict(parents=p,status=str(err),nodes=calls)

def load_prior(file):
    with (gzip.open(file,'rt') if str(file).endswith('.gz') else open(file)) as handle:
        return {tuple(row['parents']) for row in map(json.loads,handle) if row['status']=='closed'}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--base',required=True,type=Path)
    a.add_argument('--budget',type=int,default=3000)
    a.add_argument('--packets',action='store_true')
    a.add_argument('--collision-first',action='store_true')
    a.add_argument('--bands',action='store_true')
    a.add_argument('--factor-guards',action='store_true')
    a.add_argument('--only',type=Path)
    args=a.parse_args()
    if args.packets:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_factor_packets'))
        from packets import packets, weight_upper
    band_finder=None
    if args.bands:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_token_bands'))
        from search import band_witness as band_finder
    guards=None
    if args.factor_guards:
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_family_transfer'))
        from guards import make_guards as guards
    only=set(tuple(row['parents']) for row in json.loads(args.only.read_text())) if args.only else None
    prior=load_prior(args.base)
    for p in all_prefixes():
        if p in prior or (only is not None and p not in only): continue
        transfer=all(p[:k] in prior for k in range(2,len(p)))
        pp=packets(p) if args.packets else None
        r=certificate(p,args.budget,transfer,(lambda lo,hi:weight_upper(pp,lo,hi)) if pp is not None else None,args.collision_first,band_finder,guards)
        if r['status']=='closed': prior.add(p)
        print(json.dumps(r,separators=(',',':')),flush=True)
