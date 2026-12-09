"""Generate boxes for one skip, with a signed comparison at the bypass."""
import argparse,csv,json,sys
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parents[1]
from importlib.util import spec_from_file_location,module_from_spec
spec=spec_from_file_location('upstream_two_rise',ROOT/'xilon_two_rise'/'produce.py')
upstream=module_from_spec(spec);spec.loader.exec_module(upstream)
old=upstream.old
sys.path.insert(0,str(ROOT/'xilon_universal_families'))
from factors import components,capped

def cases(ledger,prior):
    doc=json.loads(prior.read_text());closed=set(doc['previous_ids'])|set(doc['ids'])
    with ledger.open() as f:
        for row in csv.DictReader(f):
            if row['statut']=='EXCLUS' or row['id'] in closed:continue
            raw,z=row['id'].rsplit(':',1)
            g=json.loads(raw);j=int(z)+1
            yield row['id'],tuple(max(t) for t in g),tuple(min(t) for t in g),j

def sparse(main,p):
    val=[{0:1}]
    for i,(f,q) in enumerate(zip(main,p)):
        t=dict(val[f]);t.update({m|(1<<i):c for m,c in val[q].items()});val.append(t)
    return val

def geom(main,p,j):
    n=len(p);skip=[i for i in range(n) if main[i]!=i]
    assert len(skip)==1
    r=skip[0];assert main[r]==r-1 and r<n-1
    mandatory={i:[i] for i,q in enumerate(p) if q==i}
    if p[r]==r-1:mandatory.setdefault(r-1,[]).append(r)
    rules={}
    for i,q in enumerate(p):
        dep=tuple(t for t in range(q+1,i+1) if t in mandatory)
        if dep:rules[i]=[tuple(a) for a in __import__('itertools').product(*(mandatory[t] for t in dep))]
    lo=[max(int(q==i),max(map(len,rules.get(i,[()])))) for i,q in enumerate(p)]
    # At the skipped step, the main terms agree and cancel. Upper bound
    # the ratio of the two remaining old normalized values by their binades.
    h=p[r-1];q=p[r]
    diff=(q>=j)-(h>=j)
    if q<=h:diff=min(-1,diff)
    return r,lo,rules,diff

def evaluation(main,p,bounds,k):
    total=sum(x for x in bounds if x is not None);d=1<<total
    v=[d]
    for i in range(k):
        q=p[i];g=bounds[i]
        v.append(v[main[i]]+(v[q]>>g if g is not None else 0))
    return v,d

def affine(main,p,bounds,k):
    v,d=evaluation(main,p,bounds,k)
    adj=[0]*(k+1);adj[k]=d
    for i in range(k-1,-1,-1):
        a=adj[i+1];g=bounds[i]
        adj[main[i]]+=a
        if g is not None:adj[p[i]]+=a>>g
    e=d.bit_length()-1
    for i in range(k):
        b=(adj[i+1]*v[p[i]])>>e
        yield i,v[k]-(b>>bounds[i] if bounds[i] is not None else 0),b,d

def upper_signed(poly,lo,hi):
    # Return an exact affine envelope in each coordinate, with the
    # remaining variables at the favorable endpoints per coefficient sign.
    scale=sum(lo)+sum(h for h in hi if h is not None)
    a=[0]*len(lo);b=[0]*len(lo);total=0
    for m,c in poly.items():
        used=[];inf=[];offset=0
        for i in range(len(lo)):
            if m>>i&1:
                used.append(i);d=lo[i] if c>0 else hi[i]
                if d is None:inf.append(i)
                else:offset+=d
        if len(inf)>1:continue
        if inf:b[inf[0]]+=c<<(scale-offset);continue
        w=c<<(scale-offset);total+=w
        for i in used:
            b[i]+=w<<(lo[i] if c>0 else hi[i])
            a[i]-=w
    return total,[(total+a[i],b[i]) for i in range(len(lo))]

def poly_bounds(terms,lo,hi):
    f=sum(1<<i for i,t in enumerate(lo) if t==hi[i])
    scale=sum(lo[i] for i in range(len(lo)) if f>>i&1)
    co=defaultdict(int);cached={0:scale}
    for t,c in terms.items():
        k=t&f
        if k not in cached:cached[k]=scale-sum(lo[i] for i in range(len(lo)) if k>>i&1)
        co[t^k]+=c<<cached[k]
    return co,scale

def positive_cycle(n,lo,rules,r,diff,groups):
    edges=[(r,r-1,-diff)]
    for i,rs in rules.items():
        for d in rs:
            b=sum(lo[k] for k in d)
            edges.extend((k,i,b-lo[k]) for k in d)
    for group in groups:
        edges.extend((i,k,0) for i,k in zip(group,group[1:]))
    dist=[0]*n
    pred=[None]*n
    active=None
    for _ in range(n):
        active=None
        for a,b,w in edges:
            if dist[a]+w>dist[b]:
                dist[b]=dist[a]+w
                pred[b]=(a,b,w)
                active=b
        if active is None:return None
    v=active
    for _ in range(n):
        if pred[v] is None:return None
        v=pred[v][0]
    start=v;path=[]
    while True:
        t=pred[v]
        if t is None:return None
        path.append(t)
        v=t[0]
        if v==start:break
        if len(path)>n:return None
    return path if sum(w for a,b,w in path)>0 else None

def cert(main,p,j,budget,prefer_collision=False,copies=False):
    n=len(p);r,lo0,rules,difference=geom(main,p,j)
    extra=[]
    if copies:
        from copy_geometry import cycles
        extra=cycles(p,r)
    exps={q for q,w in extra}
    pol=sparse(main,p)
    signed=Counter({m|(1<<r):v for m,v in pol[p[r]].items()})
    signed.subtract({m|(1<<(r-1)):v for m,v in pol[p[r-1]].items()})
    signed={m:v for m,v in signed.items() if v}
    phase=((j-1,2,False),(j,2,True),(n-1,4,False),(n,4,True))
    # Symmetry preserves all predicates, including the fixed endpoints
    # of the strict gap-difference consequence used below.
    groups=[];predicate=[pol[k] for k,_,_ in phase]+[signed]
    linear={(i,tuple(sorted(d))) for i,rs in rules.items() for d in rs}
    for i,v in enumerate(lo0):
        for g in groups:
            t=g[-1]
            if lo0[t]!=v or i in (r,r-1) or t in (r,r-1):continue
            def swap(k):return t if k==i else i if k==t else k
            def term(k):return k^((1<<t)|(1<<i)) if ((k>>t)^(k>>i))&1 else k
            if {(swap(k),tuple(sorted(swap(x) for x in z))) for k,z in linear}!=linear:continue
            if {tuple(q[swap(k)] for k in range(n)) for q in exps}!=exps:continue
            if all({term(m):c for m,c in s.items()}==s for s in predicate):g.append(i);break
        else:groups.append([i])
    factor=components(pol[-1],n);count=0;stats=Counter()
    def leaf(tag,body=None):
        stats[tag]+=1
        return tag if body is None else body
    def branch(lo,hi):
        nonlocal count
        count+=1
        if count>budget:raise TimeoutError('budget')
        log=[]
        def update(i,v,side,reason):
            if side=='lo':
                if v<=lo[i]:return False
                lo[i]=v
            else:
                if hi[i] is not None and v>=hi[i]:return False
                hi[i]=v
            log.append([reason,i,v])
            return True
        rounds=0
        while True:
            rounds+=1
            if rounds>64:raise TimeoutError('propagation-budget')
            if any(v is not None and v<u for u,v in zip(lo,hi)):
                body=leaf('empty');break
            cycle=positive_cycle(n,lo,rules,r,difference,groups)
            if cycle:
                body=leaf('cycle',['cycle',cycle]);break
            change=False
            for num,(row,path) in enumerate(extra):
                partial=[None if a<0 and hi[i] is None else a*(lo[i] if a>=0 else hi[i])
                         for i,a in enumerate(row)]
                missing=[i for i,z in enumerate(partial) if z is None]
                base=sum(z or 0 for z in partial)
                if not missing and base>0:
                    body=leaf('cumulative',['cumulative',num]);break
                indexes=missing if missing else range(n)
                for i in indexes:
                    a=row[i]
                    if not a or len(missing)>1:continue
                    other=base-(partial[i] or 0)
                    if a>0:change|=update(i,(-other)//a,'hi',['cumulative-hi',num])
                    else:change|=update(i,-((-other)//(-a)),'lo',['cumulative-lo',num])
            else:body=None
            if body is not None:break
            for i,ds in rules.items():
                for deps in ds:
                    u=sum(lo[k] for k in deps)
                    change|=update(i,u,'lo',['dio-lo',list(deps)])
                    if hi[i] is not None:
                        for k in deps:
                            change|=update(k,hi[i]-u+lo[k],'hi',['dio-hi',i,list(deps)])
            change|=update(r-1,lo[r]-difference,'lo','difference-lo')
            if hi[r-1] is not None:change|=update(r,hi[r-1]+difference,'hi','difference-hi')
            for g in groups:
                for i,k in zip(g,g[1:]):
                    change|=update(k,lo[i],'lo','sort-lo')
                    if hi[k] is not None:change|=update(i,hi[k],'hi','sort-hi')
            if change:continue
            prior=[1]
            for i,(f,q) in enumerate(zip(main[:-1],p[:-1])):
                current=prior[f]+prior[q]
                gap=lo[i]+(i>=j)-(q>=j)
                fg=(i>=j)-(f>=j)
                if i+1==j:current=min(current-max(gap,fg)-1,1<<(j-1))
                elif hi[i]==lo[i] and gap==fg:current-=1
                prior.append(current)
            if min(prior)<=0:
                body=leaf('prefix-empty');break
            bound=prior[main[-1]]+prior[p[-1]]-514-(p[-1]<j)
            if update(n-1,bound,'hi','last-gap-hi'):
                continue
            # One old operand must have the top level at a rise; at a
            # nonrise at least one must be within one level of the top.
            main_gap=(r>=j)-(main[r]>=j)
            allowed=int(r+1!=j)
            if main_gap>allowed:
                change|=update(r,allowed-(r>=j)+(p[r]>=j),'hi','skip-phase-hi')
                if change:continue
            move=None
            for k,b,want in phase:
                point=lo if want else hi
                v,d=evaluation(main,p,point,k)
                if v[-1]<b*d if want else v[-1]>=b*d:
                    body=leaf('phase',['phase',k,b,int(want)]);move='closed';break
                for i,a,s,t in affine(main,p,point,k):
                    if lo[i]==hi[i] or a>=b*t:continue
                    z=old.floor_log2_ratio(s,b*t-a) if s else -1
                    if update(i,z if want else z+1,'hi' if want else 'lo',['phase-cut',k,b,int(want)]):
                        move='again';break
                if move:break
            if move=='closed':break
            if move=='again':continue
            upper,forms=upper_signed(signed,lo,hi)
            if upper<=0:
                body=leaf('order');break
            for i,(a,b) in enumerate(forms):
                if lo[i]==hi[i]:continue
                if a<0<b:
                    m=(-a)
                    z=old.floor_log2_ratio(b,m)
                    if (b==m<<z if z>=0 else b<<-z==m):z-=1
                    change|=update(i,z,'hi','order-hi')
                if b<0<a:
                    z=old.floor_log2_ratio(-b,a)+1
                    change|=update(i,z,'lo','order-lo')
                if change:break
            if change:continue
            if capped(factor,lo,hi)<=512:
                body=leaf('factors');break
            co,scale=poly_bounds(pol[-1],lo,hi)
            tokens=sum(v.bit_count() for v in co.values())
            need=tokens-512
            if need<=0:
                body=leaf('weight');break
            full=sum(lo)
            atoms=Counter()
            for m,c in co.items():
                e=full-scale-sum(lo[k] for k in range(n) if m>>k&1)
                while c:
                    v=c&-c;c-=v
                    atoms[e+v.bit_length()-1]+=1
            total=0;m=need
            for e in sorted(atoms,reverse=True):
                z=min(m,atoms[e]);m-=z;total+=z<<e
                if not m or total>=4<<full:break
            if total<4<<full:
                body=leaf('carry');break
            w=[1]
            for i,(f,q) in enumerate(zip(main,p)):
                cap=w[f]+w[q]
                gap=lo[i]+(i>=j)-(q>=j)
                fg=(i>=j)-(f>=j)
                if i+1 in (j,n):
                    cap-=max(gap,fg)+1
                elif hi[i]==lo[i] and gap==fg:cap-=1
                if i+1==j:cap=min(cap,1<<(j-1))
                if i+1<n and cap>0:
                    g,_=poly_bounds(pol[i+1],lo,hi);cap=min(cap,sum(v.bit_count() for v in g.values()))
                w.append(cap)
                if cap<=0:break
            if len(w)<=n or w[-1]<=512:
                body=leaf('prefix');break
            openvars=[i for i in range(n) if lo[i]!=hi[i]]
            if not openvars:raise TimeoutError('relaxation-witness')
            def priority(i):
                w=hi[i]-lo[i] if hi[i] is not None else 1000
                if not prefer_collision:return w,int(i not in (r,r-1)),lo[i],i
                lost=0
                for m,b in co.items():
                    bit=1<<i
                    if m&bit and m^bit in co:
                        a=co[m^bit];lost+=a.bit_count()+b.bit_count()-((a<<lo[i])+b).bit_count()
                return -lost,w,int(i not in (r,r-1)),lo[i],i
            i=min(openvars,key=priority)
            k=lo[i] if hi[i] is None or prefer_collision else (lo[i]+hi[i])//2
            left=hi[:];left[i]=k
            right=lo[:];right[i]=k+1
            body=['split',i,k,branch(lo[:],left),branch(right,hi[:])]
            stats['split']+=1
            break
        return [log,body]
    try:
        tree=branch(list(lo0),[None]*n)
        return dict(status='closed',groups=groups,components=[a for a,_,_ in factor],proof=tree,nodes=count,
                    types=dict(stats),copy_cycles=[path for row,path in extra])
    except (TimeoutError,RecursionError) as e:
        return dict(status=str(e),nodes=count)

def rank(main,p,j):
    w=[1]
    for i,(a,b) in enumerate(zip(main,p),1):
        x=w[a]+w[b]
        if i==j:x=min(x,1<<(j-1))
        w.append(x)
    return w[-1]

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--prior',type=Path,required=True)
    a.add_argument('--count',type=int,default=158)
    a.add_argument('--offset',type=int,default=0)
    a.add_argument('--budget',type=int,default=8000)
    a.add_argument('--collision',action='store_true')
    a.add_argument('--copies',action='store_true')
    a.add_argument('--skip-ids',type=Path)
    args=a.parse_args()
    jobs=sorted(cases(args.ledger,args.prior),key=lambda x:(rank(*x[1:]),x[0]))
    if args.skip_ids:
        removed=set(json.loads(args.skip_ids.read_text())['ids'])
        jobs=[row for row in jobs if row[0] not in removed]
    for ident,f,p,j in jobs[args.offset:args.offset+args.count]:
        ans=cert(f,p,j,args.budget,args.collision,args.copies)
        print(json.dumps(dict(id=ident,**ans),separators=(',',':')),flush=True)
