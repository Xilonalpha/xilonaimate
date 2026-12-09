"""Independently replay one-skip proof trees against the frozen open register."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction
from itertools import product
from math import prod
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[1]
def module(name,rel):
    spec=spec_from_file_location(name,ROOT/rel)
    obj=module_from_spec(spec);spec.loader.exec_module(obj)
    return obj
two=module('two_independent','xilon_two_rise/check.py')
require=two.require
pow2=two.pow2

def graph(ident):
    a,color=ident.rsplit(':',1)
    pairs=json.loads(a)
    n=len(pairs);j=int(color)+1
    require(n==11 and 2<=j<=10 and all(0<=b<=q<=i for i,(q,b) in enumerate(pairs)),
            'invalid eleven-operation graph')
    f,p=map(tuple,zip(*pairs))
    skip=[i for i,q in enumerate(f) if q!=i]
    require(len(skip)==1 and 1<=skip[0]<10 and f[skip[0]]==skip[0]-1,
            'not one omission of the previous reduced value')
    return f,p,j,skip[0]

def polynomials(f,p):
    val=[{frozenset()}]
    for i,(a,b) in enumerate(zip(f,p)):
        val.append(val[a]|{q|{i} for q in val[b]})
    return val

def criteria(f,p,j,r):
    n=len(p)
    domains=[]
    for i,q in enumerate(p):
        choices=[]
        for t in range(q+1,i+1):
            if t==r-1 and p[r]==r-1:
                choices.append((t,r) if p[t]==t else (r,))
            elif p[t]==t:choices.append((t,))
        domains.append(set(product(*choices)) if choices else set())
    lo=[max(int(q==i),max((len(d) for d in domains[i]),default=0)) for i,q in enumerate(p)]
    dif=int(p[r]>=j)-int(p[r-1]>=j)
    if p[r]<=p[r-1]:dif=min(dif,-1)
    return lo,domains,dif

def mass(f,p,e,n):
    scale=sum(a for a in e[:n] if a is not None)
    root=1<<scale
    w=[root]
    for i in range(n):
        d=e[i]
        if d is None:t=0
        else:
            t=w[p[i]]>>d
            require(t<<d==w[p[i]],'inexact normalization scale')
        w.append(w[f[i]]+t)
    return Fraction(w[-1],root)

def signed_envelope(signed,lo,hi,i=None):
    a=b=Fraction(0)
    for term,c in signed.items():
        depends=i in term
        ids=term-{i}
        bounds=lo if c>0 else hi
        if any(bounds[k] is None for k in ids):continue
        value=c*pow2(-sum(bounds[k] for k in ids))
        if depends:b+=value
        else:a+=value
    return a,b

def coeffs(f,p,lo,hi):
    levels=[{frozenset():Fraction(1)}]
    for i,(a,b) in enumerate(zip(f,p)):
        g=defaultdict(Fraction,levels[a])
        for indices,c in levels[b].items():
            if hi[i]==lo[i]:c/=1<<lo[i]
            else: indices=indices|{i}
            g[indices]+=c
        levels.append(g)
    return levels

def verify(data,known):
    f,p,j,r=graph(data['id']);n=len(p)
    l0,rules,diff=criteria(f,p,j,r)
    terms=polynomials(f,p)
    signed=Counter({t|{r}:1 for t in terms[p[r]]})
    signed.subtract({t|{r-1}:1 for t in terms[p[r-1]]})
    signed={m:c for m,c in signed.items() if c}
    W=[1]
    for a,b in zip(f[:j],p[:j]):W.append(W[a]+W[b])
    def first_bound_available():
        return W[-1]<=1<<(j-1) or tuple(p[:j]) in known and all(f[i]==i for i in range(j))
    phase={(j-1,2,0),(j,2,1),(n-1,4,0),(n,4,1)}
    forms=[]
    admissible={(i,i+1,0,0) for i in range(n)}|{(r+1,r,0,0)}
    admissible|={(i+1,q+1,i,-1) for i,q in enumerate(p)}
    admissible|={(q,i+1,i,1) for i,q in enumerate(p)}
    for cycle in data.get('copy_cycles',[]):
        require(bool(cycle),'empty cumulative shift cycle')
        row=[0]*n
        for pos,(a,b,i,coef) in enumerate(cycle):
            require((a,b,i,coef) in admissible and b==cycle[(pos+1)%len(cycle)][0],
                    'invalid cumulative shift edge')
            row[i]+=coef
        require(any(row),'zero cumulative shift constraint')
        forms.append(tuple(row))
    basis=set(forms)
    groups=data['groups']
    require(sorted(x for s in groups for x in s)==list(range(n)) and
            all(s and s==sorted(set(s)) for s in groups),'bad ordering partition')
    before={};after={}
    linear={(i,frozenset(d)) for i,rs in enumerate(rules) for d in rs}
    for s in groups:
        for i,k in zip(s,s[1:]):
            require(l0[i]==l0[k] and i not in (r,r-1) and k not in (r,r-1),'invalid order domain')
            def swap(z):return k if z==i else i if z==k else z
            def swap_term(m):return frozenset(map(swap,m))
            require({(swap(v),swap_term(d)) for v,d in linear}==linear,'bad equality of linear constraints')
            require({tuple(co[swap(a)] for a in range(n)) for co in basis}==basis,
                    'bad symmetry of cumulative shift constraints')
            for size,_,_ in phase:
                require({swap_term(z) for z in terms[size]}==terms[size],'phase polynomial is not invariant')
            require({swap_term(m):c for m,c in signed.items()}==signed,'order comparison not invariant')
            before[k]=i;after[i]=k
    components=data['components']
    require(sorted(i for row in components for i in row)==list(range(n)) and
            all(row and len(set(row))==len(row) for row in components),'bad factor partition')
    plist=[];combined={frozenset()}
    for comp in components:
        bits=frozenset(comp);subset={m&bits for m in terms[-1]}
        combined={a|b for a in combined for b in subset}
        plist.append((bits,subset,len(subset)==1<<len(bits)))
    require(combined==terms[-1],'not a multiplicative factorization')
    stats=Counter()
    def cumulative_min(num,lo,hi,skip=None):
        require(type(num) is int and 0<=num<len(forms),'invalid cumulative inequality index')
        x=0
        for i,k in enumerate(forms[num]):
            if i==skip or not k:continue
            u=lo[i] if k>0 else hi[i]
            require(u is not None,'unbounded cumulative lower endpoint')
            x+=k*u
        return x
    def past_caps(lo,hi):
        require(first_bound_available(),'missing first-rise proof')
        w=[1]
        for i,(a,b) in enumerate(zip(f[:-1],p[:-1])):
            c=w[a]+w[b]
            gap=lo[i]+int(i>=j)-int(b>=j)
            fg=int(i>=j)-int(a>=j)
            if i+1==j:c=min(c-max(gap,fg)-1,1<<(j-1))
            elif hi[i]==lo[i] and gap==fg:c-=1
            w.append(c)
        return w
    def visit(tree,lo,hi):
        log,node=tree
        for reason,i,k in log:
            require(type(i) is int and 0<=i<n and type(k) is int,'invalid coordinate cut')
            if isinstance(reason,list):
                tag,*args=reason
                if tag=='dio-lo':
                    (d,)=args
                    require(tuple(d) in rules[i] and k<=sum(lo[z] for z in d),'invalid mixed lower bound')
                    side='lo'
                elif tag=='dio-hi':
                    owner,d=args
                    require(0<=owner<n and tuple(d) in rules[owner] and i in d and hi[owner] is not None and
                            k>=hi[owner]-sum(lo[z] for z in d if z!=i),'invalid mixed upper bound')
                    side='hi'
                elif tag in ('cumulative-lo','cumulative-hi'):
                    (num,)=args
                    at=cumulative_min(num,lo,hi,i)
                    v=forms[num][i]
                    upper=tag=='cumulative-hi'
                    require((v>0 if upper else v<0) and at+v*(k+1 if upper else k-1)>0,
                            'omitted cumulative tail not excluded')
                    side='hi' if upper else 'lo'
                else:
                    size,b,greater=args
                    require(tag=='phase-cut' and (size,b,greater) in phase and i<size,'invalid phase domain')
                    tested=(lo if greater else hi)[:];tested[i]=k+1 if greater else k-1
                    require(all(z is None or z>=0 for z in tested),'invalid phase endpoint')
                    v=mass(f,p,tested,size)
                    require(v<b if greater else v>=b,'invalid phase endpoint sign')
                    side='hi' if greater else 'lo'
            elif reason=='difference-lo':
                require(i==r-1 and k<=lo[r]-diff,'invalid lower gap difference')
                side='lo'
            elif reason=='difference-hi':
                require(i==r and hi[r-1] is not None and k>=hi[r-1]+diff,'invalid upper gap difference')
                side='hi'
            elif reason=='last-gap-hi':
                w=past_caps(lo,hi)
                require(i==10 and w[f[-1]]+w[p[-1]]-(k+2+int(p[-1]<j))<=512,
                        'omitted terminal-gap tail is not certified')
                side='hi'
            elif reason=='skip-phase-hi':
                allowed=int(r+1!=j)
                require(i==r and (r>=j)-(f[r]>=j)>allowed and k>=allowed-(r>=j)+(p[r]>=j),
                         'invalid leading-level restriction')
                side='hi'
            elif reason=='sort-lo':
                require(i in before and k<=lo[before[i]],'invalid ordered lower bound');side='lo'
            elif reason=='sort-hi':
                require(i in after and hi[after[i]] is not None and
                        k>=hi[after[i]],'invalid ordered upper bound');side='hi'
            elif reason in ('order-lo','order-hi'):
                a,b=signed_envelope(signed,lo,hi,i)
                upper=reason=='order-hi'
                t=k+1 if upper else k-1
                require(t>=0 and (b>0 if upper else b<0) and a+b*pow2(-t)<=0,
                        'omitted strict order tail not certified')
                side='hi' if upper else 'lo'
            else:raise ValueError('unknown cut')
            if side=='lo':
                require(k>lo[i],'invalid lower progress');lo[i]=k
            else:
                require(hi[i] is None or k<hi[i],'invalid upper progress');hi[i]=k

        if isinstance(node,list) and node[0]=='split':
            _,i,k,left,right=node
            require(type(i) is int and type(k) is int and 0<=i<n and lo[i]<=k and
                    (hi[i] is None or k<hi[i]),'incomplete split')
            h=hi[:];h[i]=k
            l=lo[:];l[i]=k+1
            stats['split']+=1
            visit(left,lo[:],h);visit(right,l,hi[:])
            return
        if isinstance(node,list) and node[0]=='cycle':
            _,edges=node
            require(bool(edges),'empty linear cycle')
            for pos,(a,b,w) in enumerate(edges):
                require(all(type(t) is int for t in (a,b,w)) and 0<=a<n and 0<=b<n,
                        'invalid cycle column')
                require(a==edges[(pos+1)%len(edges)][1],'cycle does not connect')
                require((a==r and b==r-1 and w<=-diff) or
                        (before.get(b)==a and w<=0) or
                        any(a in d and w<=sum(lo[k] for k in d if k!=a) for d in rules[b]),
                        'unjustified cycle edge')
            require(sum(w for _,_,w in edges)>0,'nonpositive cycle')
            stats['cycle']+=1;return
        if isinstance(node,list) and node[0]=='phase':
            _,size,b,greater=node
            require((size,b,greater) in phase,'wrong phase assertion')
            v=mass(f,p,lo if greater else hi,size)
            require(v<b if greater else v>=b,'phase not contradicted')
            stats['phase']+=1;return
        if node=='empty':
            require(any(a is not None and b>a for a,b in zip(hi,lo)),'box not empty')
        elif isinstance(node,list) and node[0]=='cumulative':
            _,num=node
            require(cumulative_min(num,lo,hi)>0,'cumulative inequality not contradicted')
            stats['cumulative']+=1;return
        elif node=='prefix-empty':
            require(min(past_caps(lo,hi))<=0,'positive prefix not contradicted')
        elif node=='order':
            a,b=signed_envelope(signed,lo,hi)
            require(a<=0,'strict order not contradicted')
        elif node=='factors':
            total=1;fixed={i for i in range(n) if lo[i]==hi[i]}
            for vars,poly,pure in plist:
                u=defaultdict(Fraction)
                for s in poly:u[s-fixed]+=pow2(-sum(lo[i] for i in s&fixed))
                w=sum(c.numerator.bit_count() for c in u.values())
                if pure:
                    a=prod(1+(pow2(-hi[z]) if hi[z] is not None else Fraction(0)) for z in vars)
                    for b in range(1,len(vars)):
                        k=len(vars)-b
                        if 1<=k<=9 and a>=1<<b:w=min(w,1<<k)
                total*=w
            require(total<=512,'component capacity too large')
        elif node in ('weight','carry','prefix'):
            values=coeffs(f,p,lo,hi)
            weights=[sum(c.numerator.bit_count() for c in w.values()) for w in values]
            if node=='weight':require(weights[-1]<=512,'not a weight obstruction')
            elif node=='carry':
                tokens=[]
                for variables,c in values[-1].items():
                    shift=sum(lo[i] for i in variables)
                    for t in range(c.numerator.bit_length()):
                        if c.numerator>>t&1:tokens.append(Fraction(1<<t,c.denominator<<shift))
                k=len(tokens)-512
                require(k>0 and sum(sorted(tokens,reverse=True)[:k])<4,'not enough guaranteed carries')
            else:
                require(first_bound_available(),'missing first-rise proof')
                w=[1];empty=False
                for i,(a,b) in enumerate(zip(f,p)):
                    c=w[a]+w[b]
                    gap=lo[i]+int(i>=j)-int(b>=j)
                    fg=int(i>=j)-int(a>=j)
                    if i+1 in (j,n):c-=max(gap,fg)+1
                    elif hi[i]==lo[i] and gap==fg:c-=1
                    if i+1==j:c=min(c,1<<(j-1))
                    if i+1<n:c=min(c,weights[i+1])
                    if c<=0:
                        empty=True;break
                    w.append(c)
                require(empty or w[-1]<=512,'not a prefix-carry obstruction')
        else:raise ValueError('unknown proof leaf')
        stats[node]+=1
    visit(data['proof'],l0,[None]*n)
    require(sum(stats.values())==data['nodes'] and dict(stats)==data['types'],'bad receipt')
    return stats

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--base',type=Path)
    a.add_argument('--boxed',action='append',type=Path)
    a.add_argument('--ten',type=Path)
    a.add_argument('--ledger',required=True,type=Path)
    a.add_argument('--prior',required=True,type=Path)
    a.add_argument('--out-ledger',type=Path)
    a.add_argument('certificates',type=Path)
    args=a.parse_args()
    prior=json.loads(args.prior.read_text());old=set(prior['previous_ids'])|set(prior['ids'])
    ledger_hash=hashlib.sha256(args.ledger.read_bytes()).hexdigest()
    require(ledger_hash==prior['source_ledger_sha256'],'source ledger hash mismatch')
    with args.ledger.open(newline='') as f:
        reader=csv.DictReader(f);columns=reader.fieldnames;all_rows=list(reader)
    baseline={row['id']:row for row in all_rows if row['statut']!='EXCLUS'}
    require(len(baseline)==2448 and old<=baseline.keys() and len(old)==2290,
            'unexpected opening ledger')
    data=(args.base,args.boxed,args.ten)
    require(not any(data) or all(data),'provide all or none of the first-rise archives')
    known=two.first_catalog(args) if all(data) else {}
    two.replay(two.path_default(),11)
    checked=set();stats=Counter()
    for row in two.base.rows(args.certificates):
        if row.get('status')!='closed':continue
        ident=row['id']
        require(ident in baseline and ident not in old|checked,'not a new registered ID')
        stats.update(verify(row,known))
        checked.add(ident)
    if args.out_ledger:
        require(args.out_ledger.resolve()!=args.ledger.resolve(),'refusing to alter source ledger')
        with args.out_ledger.open('x',newline='') as f:
            w=csv.DictWriter(f,fieldnames=columns);w.writeheader()
            for row in all_rows:
                if row['id'] in old|checked:
                    row=dict(row);row['statut']='EXCLUS'
                    reason='one_skip_v1' if row['id'] in checked else 'published_independent_proof'
                    row['surse']=';'.join(y for y in (row['surse'],reason) if y)
                w.writerow(row)
    print(json.dumps(dict(preceding_open=158,remaining=158-len(checked),new_exclusions=len(checked),
                          former_conditional_reproved=sum(baseline[k]['statut']=='EXCLUS_CU_CLIFT' for k in checked),
                          previous_ids=sorted(old),ids=sorted(checked),source_ledger_sha256=ledger_hash,
                          nodes=dict(stats)),sort_keys=True))
