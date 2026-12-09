"""Independent exact replay for two-rise certificates from the open ledger."""
import argparse,csv,hashlib,json,sys
from pathlib import Path
from fractions import Fraction
from collections import Counter,defaultdict
from math import prod
from importlib.util import spec_from_file_location,module_from_spec
ROOT=Path(__file__).resolve().parents[1]
def module(name,relative):
    s=spec_from_file_location(name,ROOT/relative)
    m=module_from_spec(s);s.loader.exec_module(m);return m
family=module('family_check','xilon_family_transfer/check.py')
base=family.boxed
require=base.require
sys.path.insert(0,str(ROOT/'xilon_factor_packets'))
from replay import verified_packets
from binomial import replay,path_default

def support(p):
    terms=[{frozenset()}]
    for i,q in enumerate(p):
        terms.append(terms[-1]|{s|{i} for s in terms[q]})
    return terms

def group_mass(p,lo,hi):
    levels=[{frozenset():Fraction(1)}]
    for i,q in enumerate(p):
        current=defaultdict(Fraction,levels[-1])
        for variables,c in levels[q].items():
            if lo[i]==hi[i]:c/=1<<lo[i]
            else:variables=variables|{i}
            current[variables]+=c
        levels.append(current)
    return levels

def pow2(e):
    return Fraction(1<<e) if e>=0 else Fraction(1,1<<-e)

def first_catalog(args):
    known,packet=family.load(args.base,args.boxed)
    graphs=list(base.base.generate_forward(10))
    require(len(graphs)==110 and all(p==i for g,w in graphs for i,(p,q) in enumerate(g)),
            'unexpected ten-operation scope')
    universe={tuple(q for p,q in graph[:k]) for graph,w in graphs for k in range(2,11)}
    for row in base.rows(args.ten):
        if row['kind']=='transfer':family.transfer(row['certificate'],known,universe)
        else:
            require(row['kind']=='boxed','invalid ten-operation stage')
            p=base.verify(row['certificate'],known,packet)
            require(p in universe and p not in known,'unexpected ten-operation box')
            known[p]=True
    require(set(known)==universe and len(universe)==378,'unproved first-rise catalog')
    return known

def integer_mass(p,limits,n):
    # Direct evaluation, independently recomputed for the chosen cut.
    # No producer-side affine coefficients enter the verifier.
    scale=sum(v for v in limits[:n] if v is not None)
    root=1<<scale
    values=[root]
    for i in range(n):
        exponent=limits[i]
        if exponent is None:
            values.append(values[-1])
        else:
            q,rem=divmod(values[p[i]],1<<exponent)
            require(rem==0,'inexact scale in dyadic evaluation')
            values.append(values[-1]+q)
    return Fraction(values[-1],root)

def scaled_group_mass(p,lo,hi):
    # Independent circuit recurrence in a common power-of-two scale.
    # A shift is divided exactly, even if the corresponding coefficient
    # would reduce its denominator when represented as a Fraction.
    fixed=sum(1<<i for i in range(len(p)) if lo[i]==hi[i])
    scale=sum(lo[i] for i in range(len(p)) if fixed>>i&1)
    levels=[{0:1<<scale}]
    for i,older in enumerate(p):
        current=defaultdict(int,levels[-1])
        for variables,c in levels[older].items():
            if fixed>>i&1:
                t=c>>lo[i]
                require(t<<lo[i]==c,'inexact coefficient scale')
            else:
                variables|=1<<i
                t=c
            current[variables]+=t
        levels.append(current)
    return levels,scale,fixed

def verify(data,ident,known,universal=False,proven_tails=(),integer_endpoints=False):
    edge,b=ident.rsplit(':',1)
    g=json.loads(edge)
    n=len(g);j=int(b)+1
    require((2<=n<=11 if universal else n==11 and 2<=j<=10) and
            all(a==i and 0<=z<=i for i,(a,z) in enumerate(g)),
            'not an admissible latest-parent graph')
    goal=1<<(n-2)
    mass_eval=integer_mass if integer_endpoints else base.mass
    p=tuple(z for a,z in g)
    require(tuple(data['parents'])==p and data['rise']==(0 if universal else j),'graph/colour mismatch')
    if not universal:
        W=[1]
        for q in p[:j]:W.append(W[-1]+W[q])
        require(W[-1]<=1<<(j-1) or p[:j] in known,'missing first-rise proof')
    tail=data.get('tail',False)
    require(type(tail) is bool and (not tail or universal and p[-1]==n-1 and p[:-1] in proven_tails),
            'unproved pure tail transfer')
    lo0=list(base.base.profiles(p))
    rules={i:{k for k in range(q+1,i) if p[k]==k} for i,q in enumerate(p) if q<i}
    rules={i:r for i,r in rules.items() if r}
    checkpoints={(n,4,1)} if universal else {(j-1,2,0),(j,2,1),(10,4,0),(11,4,1)}
    permitted=checkpoints|({(n-1,4,0)} if tail else set())
    states=support(p)
    def check_factor(i,k,kind):
        require(type(i) is int and type(k) is int and 0<=i<n and 0<=k<n and i!=k,
                'bad factor variables')
        t={i,k}
        core={s for s in states[-1] if not s&t}
        f=[frozenset(),frozenset({i}),frozenset({k})]
        if kind=='product':f.append(frozenset(t))
        else:require(kind=='ternary','bad guard kind')
        cap=3 if kind=='product' else 2
        require(cap*len(core)<=goal and {a|b for a in core for b in f}==states[-1],
                'factor guard not proved')
    for i,k in data.get('zero',[]):
        require(lo0[i]==0,'zero already absent')
        check_factor(i,k,'ternary')
        lo0[i]=1
    before={};after={}
    groups=data['groups']
    require(sorted(v for r in groups for v in r)==list(range(n)) and
            all(r and list(r)==sorted(set(r)) for r in groups),'bad ordering partition')
    for group in groups:
        for i,k in zip(group,group[1:]):
            require(lo0[i]==lo0[k] and all(i!=a and k!=a and (i in deps)==(k in deps)
                                         for a,deps in rules.items()),'unsound swap domain')
            for size,_,_ in checkpoints:
                swap={frozenset(k if z==i else i if z==k else z for z in s) for s in states[size]}
                require(swap==states[size],'unsound swap at a phase boundary')
            before[k]=i;after[i]=k
    separation=set()
    for i,k,kind in data.get('strict',[]):
        check_factor(i,k,kind)
        require(before.get(k)==i and (i,k) not in separation,'strict gap lacks checked order')
        separation.add((i,k))
    packet_layout=verified_packets(states[-1],p)
    components=data.get('components',[])
    components_poly=[]
    if components:
        require(sorted(i for row in components for i in row)==list(range(n)) and
                all(row and len(set(row))==len(row) for row in components),'bad factor partition')
        combined={frozenset()}
        for comp in components:
            bits=frozenset(comp);subset={m&bits for m in states[-1]}
            combined={a|b for a in combined for b in subset}
            components_poly.append((comp,subset,len(subset)==1<<len(comp)))
        require(combined==states[-1],'not a multiplicative factorization')
    packet_budget=None
    stats=Counter()
    def prior_caps(lo,hi):
        w=[1]
        for i,q in enumerate(p[:-1]):
            z=w[-1]+w[q]
            if i+1==j:z=min(z-lo[i]-1,1<<(j-1))
            elif hi[i]==lo[i] and lo[i]+int(i>=j)-int(q>=j)==0:z-=1
            w.append(z)
        return w
    def visit(tree,lo,hi):
        nonlocal packet_budget
        log,node=tree
        for reason,i,k in log:
            require(type(i) is int and 0<=i<n and type(k) is int,'invalid coordinate cut')
            if isinstance(reason,list):
                tag,size,bnd,want=reason
                require(tag=='phase-cut' and (size,bnd,want) in permitted and
                        i<size and k>=0,'invalid phase domain')
                side='hi' if want else 'lo'
                tested=(lo if want else hi)[:]
                tested[i]=k+1 if want else k-1
                require(all(g is None or g>=0 for g in tested),'bad test point')
                v=mass_eval(p,tested,size)
                require(v<bnd if want else v>=bnd,'inaccurate phase cut')
            elif reason=='last-carry-hi':
                require(not universal,'phase-specific carry in universal tree')
                w=prior_caps(lo,hi)
                require(i==10 and w[-1]+w[p[-1]]-(k+2+int(p[-1]<j))<=512,
                        'omitted terminal-gap tail is not certified')
                side='hi'
            else:
                require(reason in ('sort-lo','sort-hi','dio-lo','dio-hi'),'unknown coordinate cut')
                side=reason[-2:]
                if reason=='sort-lo':
                    require(i in before and k<=lo[before[i]]+int((before[i],i) in separation),'bad ordering lower bound')
                elif reason=='sort-hi':
                    require(i in after and hi[after[i]] is not None and
                            k>=hi[after[i]]-int((i,after[i]) in separation),'bad ordering upper bound')
                elif reason=='dio-lo':
                    require(i in rules and k<=sum(lo[a] for a in rules[i]),'bad mixed lower bound')
                elif reason=='dio-hi':
                    require(any(i in deps and hi[a] is not None and
                                k>=hi[a]-sum(lo[z] for z in deps if z!=i)
                                for a,deps in rules.items()),'bad mixed upper bound')
            if side=='lo':
                require(k>lo[i],'nonprogressing lower bound');lo[i]=k
            else:
                require(hi[i] is None or k<hi[i],'nonprogressing upper bound');hi[i]=k
        if isinstance(node,list) and node[0]=='split':
            _,i,k,left,right=node
            require(type(i) is int and type(k) is int and 0<=i<n and lo[i]<=k and
                    (hi[i] is None or k<hi[i]),'invalid complete split')
            h=hi[:];h[i]=k
            l=lo[:];l[i]=k+1
            stats['split']+=1
            visit(left,lo[:],h);visit(right,l,hi[:])
            return
        if isinstance(node,list) and node[0]=='phase':
            _,size,bnd,want=node
            require((size,bnd,want) in permitted,'wrong sign bound')
            v=mass_eval(p,lo if want else hi,size)
            require(v<bnd if want else v>=bnd,'phase not contradicted')
            stats['phase']+=1;return
        if node=='empty':
            require(any(a is not None and b>a for a,b in zip(hi,lo)),'nonempty interval')
        elif node=='prefix-empty':
            require(not universal and min(prior_caps(lo,hi))<=0,'positive prefix not contradicted')
        elif node=='component-product':
            require(bool(components_poly),'missing factorization')
            total=1
            for variables,poly,pure in components_poly:
                fixed={i for i in variables if lo[i]==hi[i]}
                grouped=defaultdict(Fraction)
                for m in poly:grouped[m-fixed]+=pow2(-sum(lo[i] for i in m&fixed))
                cap=sum(c.numerator.bit_count() for c in grouped.values())
                if pure:
                    a=prod(1+(pow2(-hi[i]) if hi[i] is not None else Fraction(0)) for i in variables)
                    for size in range(1,len(variables)):
                        k=len(variables)-size
                        if 1<=k<=9 and a>=1<<size:cap=min(cap,1<<k)
                total*=cap
            require(total<=goal,'component product cap not proved')
        elif node=='packet-budget':
            if packet_budget is None:
                packet_budget=module('packet_budget_check','xilon_packet_budget/replay.py').replay
            require(packet_budget(p,states[-1],lo,hi,goal+1,4),'packet binades admit the target')
        elif node=='packet':
            cap=0
            for factors in packet_layout:
                fixed=[lo[i] for i in factors if lo[i]==hi[i]]
                bound=prod(1+(1<<d) for d in fixed).bit_count()<<(len(factors)-len(fixed))
                minimum=prod(1+pow2(-hi[i]) if hi[i] is not None else Fraction(1) for i in factors)
                for b in range(1,len(factors)+1):
                    small=len(factors)-b
                    if small<=9 and minimum>=1<<b:bound=min(bound,1<<small)
                cap+=bound
            require(cap<=goal,'packet capacity too large')
        elif integer_endpoints and node in ('weight','transport'):
            table,scale,fixed=scaled_group_mass(p,lo,hi)
            end=table[-1]
            raw=sum(c.bit_count() for c in end.values())
            if node=='weight':
                require(raw<=goal,'too many token weights')
            else:
                k=raw-goal
                require(k>0,'unnecessary leading transport')
                offset=sum(lo[i] for i in range(n) if not fixed>>i&1)
                atoms=[]
                for variables,c in end.items():
                    shift=offset-sum(lo[i] for i in range(n) if variables>>i&1)
                    while c:
                        v=c&-c;c-=v
                        atoms.append(v<<shift)
                require(sum(sorted(atoms,reverse=True)[:k])<4<<(scale+offset),
                        'not enough guaranteed carries')
        elif node in ('weight','transport','first-rise-carry'):
            state=group_mass(p,lo,hi)
            per_step=[sum(c.numerator.bit_count() for c in m.values()) for m in state]
            if node=='weight':
                require(per_step[-1]<=goal,'too many token weights')
            elif node=='transport':
                a=[]
                for variables,c in state[-1].items():
                    exponent=sum(lo[i] for i in variables)
                    for i in range(c.numerator.bit_length()):
                        if c.numerator>>i&1:a.append(Fraction(1<<i,c.denominator<<exponent))
                k=len(a)-goal
                require(k>0 and sum(sorted(a,reverse=True)[:k])<4,'not enough guaranteed carries')
            else:
                require(not universal,'phase-specific transport in universal tree')
                cap=[1];empty=False
                for i,q in enumerate(p):
                    gap=lo[i]+int(i>=j)-int(q>=j)
                    z=cap[-1]+cap[q]
                    if i+1 in (j,n):z-=gap+1
                    elif hi[i]==lo[i] and gap==0:z-=1
                    if i+1==j:z=min(z,1<<(j-1))
                    if i+1<n:z=min(z,per_step[i+1])
                    if z<=0:
                        empty=True;break
                    cap.append(z)
                require(empty or cap[-1]<=512,'first-rise weight transfer insufficient')
        else:raise ValueError('unknown leaf')
        stats[node]+=1
    visit(data['proof'],lo0,[None]*n)
    require(sum(stats.values())==data['nodes'] and dict(stats)==data['types'],'bad receipt')
    return stats

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--base',required=True,type=Path)
    a.add_argument('--boxed',required=True,action='append',type=Path)
    a.add_argument('--ten',required=True,type=Path)
    a.add_argument('--ledger',required=True,type=Path)
    a.add_argument('--out-ledger',type=Path)
    a.add_argument('certificates',type=Path)
    args=a.parse_args()
    known=first_catalog(args)
    replay(path_default(),11)
    with args.ledger.open(newline='') as f:
        reader=csv.DictReader(f)
        original=list(reader)
        columns=reader.fieldnames
    remaining={r['id'] for r in original if r['statut']!='EXCLUS'}
    previous_conditional={r['id'] for r in original if r['statut']=='EXCLUS_CU_CLIFT'}
    require(len(remaining)==2448,'unexpected ledger checkpoint')
    checked=set();stats=Counter()
    for row in base.rows(args.certificates):
        if row['status']!='closed':continue
        ident=row['id']
        require(ident in remaining and ident not in checked,'not a unique open case')
        stats.update(verify(row,ident,known))
        checked.add(ident)
    if args.out_ledger:
        require(args.out_ledger.resolve()!=args.ledger.resolve(),'refusing to alter original ledger')
        with args.out_ledger.open('x',newline='') as f:
            writer=csv.DictWriter(f,fieldnames=columns)
            writer.writeheader()
            for row in original:
                if row['id'] in checked:
                    row=dict(row)
                    row['statut']='EXCLUS'
                    row['surse']=';'.join(x for x in (row['surse'],'two_rise_box_v1') if x)
                writer.writerow(row)
    print(json.dumps(dict(preceding_open=len(remaining),new_exclusions=len(checked),
                          remaining=len(remaining-checked),nodes=dict(stats),ids=sorted(checked),
                          source_ledger_sha256=hashlib.sha256(args.ledger.read_bytes()).hexdigest(),
                          former_conditional_reproved=len(checked&previous_conditional)),sort_keys=True))
