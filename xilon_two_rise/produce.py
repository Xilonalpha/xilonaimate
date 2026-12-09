"""Generate exact boxes for latest-parent graphs with two prescribed rises."""
import argparse, csv, json, sys
from pathlib import Path
from collections import Counter, defaultdict
from importlib.util import spec_from_file_location, module_from_spec
ROOT=Path(__file__).resolve().parents[1]
spec=spec_from_file_location('searching',ROOT/'xilon_gap_domains'/'produce.py')
old=module_from_spec(spec);spec.loader.exec_module(old)
sys.path.insert(0,str(ROOT/'xilon_factor_packets'))
from packets import packets

def candidates(ledger):
    with open(ledger) as f:
        for row in csv.DictReader(f):
            if row['statut']=='EXCLUS':continue
            raw,z=row['id'].rsplit(':',1)
            g=json.loads(raw)
            if len(g)!=11 or not all(max(pair)==i for i,pair in enumerate(g)):continue
            yield row['id'],tuple(min(pair) for pair in g),int(z)+1

def phases(j,n=11):
    if j==0:return [(n,4,True)]
    return [(j-1,2,False),(j,2,True),(n-1,4,False),(n,4,True)]

def conditions(j,n,tail):
    return phases(j,n)+([(n-1,4,False)] if tail else [])

def groups(p,polys,lo,rules,j):
    tests=[set(polys[k]) for k,_,_ in phases(j,len(p))]
    pool=[]
    for i,b in enumerate(lo):
        for g in pool:
            q=g[-1]
            if lo[q]!=b or q in rules or i in rules or any((q in deps)!=(i in deps) for deps in rules.values()):
                continue
            def swap(s):
                return s^((1<<q)|(1<<i)) if ((s>>q)^(s>>i))&1 else s
            if all(all(swap(s) in f for s in f) for f in tests):
                g.append(i);break
        else:pool.append([i])
    return pool

def signs(p,lo,hi,j,tail=False):
    for k,b,greater in conditions(j,len(p),tail):
        values,d=old.box_values(p,lo if greater else hi,k)
        if (values[-1]<b*d) if greater else (values[-1]>=b*d):
            return ['phase',k,b,int(greater)]

def all_affine(p,bounds,k):
    values,d=old.box_values(p,bounds,k)
    adj=[0]*(k+1);adj[k]=d
    for i in range(k-1,-1,-1):
        v=bounds[i]
        adj[i]+=adj[i+1]
        if v is not None:adj[p[i]]+=adj[i+1]>>v
    shift=d.bit_length()-1
    for i in range(k):
        a=(adj[i+1]*values[p[i]])>>shift
        v=bounds[i]
        yield i,values[-1]-(a>>v if v is not None else 0),a,d

def packet_cap(P,lo,hi):
    ans=0
    for factors,_ in P:
        x=y=known=1
        fixed=0
        for i in factors:
            if hi[i] is not None:
                z=1<<hi[i]
                x*=z+1;y*=z
                if lo[i]==hi[i]:known*=z+1;fixed+=1
        m=len(factors); cap=known.bit_count()<<(m-fixed)
        level=old.floor_log2_ratio(x,y)
        if 1<=level<=m and m-level<=9:
            cap=min(cap,1<<(m-level))
        ans+=cap
    return ans

def certificate(p,j,budget,collision=False,guard=False,packet_engine=None,component_engine=None,tail=False):
    n=len(p); goal=1<<(n-2)
    if tail and (j!=0 or p[-1]!=n-1):raise ValueError('bad tail transfer')
    pol=old.poly(p)
    low=old.minima(p)
    rules={i:r for i,r in old.constraints(p).items() if r}
    low=list(low);zero=[];strict=[]
    def factor(i,k,both,weight):
        a,b=1<<i,1<<k
        core={m for m in pol[-1] if not m&(a|b)}
        monomials=[0,a,b]+([a|b] if both else [])
        return len(core)*weight<=goal and {m|v for m in core for v in monomials}==set(pol[-1])
    if guard:
        for i in range(n):
            if low[i]!=0:continue
            for k in range(n):
                if i!=k and factor(i,k,False,2):
                    zero.append([i,k]);low[i]=1;break
    ordering=groups(p,pol,low,rules,j)
    if guard:
        for g in ordering:
            for a,b in zip(g,g[1:]):
                if factor(a,b,False,2):strict.append([a,b,'ternary'])
                elif factor(a,b,True,3):strict.append([a,b,'product'])
    separation={(a,b) for a,b,_ in strict}
    P=packets(p)
    component_shapes=component_engine[0](pol[-1],n) if component_engine else None
    count=0;why=Counter()
    def leaf(k,node=None):
        why[k]+=1
        return k if node is None else node
    def visit(lo,hi):
        nonlocal count
        count+=1
        if count>budget:raise TimeoutError('budget')
        log=[]
        def update(i,k,side,reason):
            if side=='lo':
                if k<=lo[i]:return False
                lo[i]=k
            else:
                if hi[i] is not None and k>=hi[i]:return False
                hi[i]=k
            log.append([reason,i,k])
            return True

        while True:
            if any(u is not None and u<l for l,u in zip(lo,hi)):
                body=leaf('empty');break
            rejected=signs(p,lo,hi,j,tail)
            if rejected:
                body=leaf('phase',rejected);break
            changed=False
            for i,deps in rules.items():
                changed|=update(i,sum(lo[k] for k in deps),'lo','dio-lo')
                if hi[i] is not None:
                    for k in deps:
                        changed|=update(k,hi[i]-sum(lo[t] for t in deps if t!=k),'hi','dio-hi')
            for g in ordering:
                for a,b in zip(g,g[1:]):
                    delta=int((a,b) in separation)
                    changed|=update(b,lo[a]+delta,'lo','sort-lo')
                    if hi[b] is not None:changed|=update(a,hi[b]-delta,'hi','sort-hi')
            if changed:continue
            if j:
                prior=[1]
                for i,q in enumerate(p[:-1]):
                    cap=prior[-1]+prior[q]
                    if i+1==j:
                        cap=min(cap-lo[i]-1,1<<(j-1))
                    elif hi[i]==lo[i] and lo[i]+int(i>=j)-int(q>=j)==0:
                        cap-=1
                    prior.append(cap)
                if min(prior)<=0:
                    body=leaf('prefix-empty');break
                extra=int(p[-1]<j)
                dangerous=prior[-1]+prior[p[-1]]-goal-2-extra
                if update(n-1,dangerous,'hi','last-carry-hi'):
                    continue
            for k,b,greater in conditions(j,n,tail):
                limits=lo if greater else hi
                for i,a,c,d in all_affine(p,limits,k):
                    if lo[i]==hi[i]:continue
                    if a<b*d:
                        e=old.floor_log2_ratio(c,b*d-a)
                        changed|=update(i,e if greater else e+1,'hi' if greater else 'lo',
                                        ['phase-cut',k,b,int(greater)])
            if changed:continue
            if component_engine and component_engine[1](component_shapes,lo,hi)<=goal:
                body=leaf('component-product');break
            if packet_cap(P,lo,hi)<=goal:
                body=leaf('packet');break
            if packet_engine is not None and packet_engine(P,lo,hi):
                body=leaf('packet-budget');break
            fixed=sum((1<<i) for i in range(n) if lo[i]==hi[i])
            scale=sum(lo[i] for i in range(n) if lo[i]==hi[i])
            offsets={0:0}
            def coefficients(k):
                out=defaultdict(int)
                for m in pol[k]:
                    z=m&fixed
                    if z not in offsets:
                        offsets[z]=sum(lo[i] for i in range(n) if z>>i&1)
                    out[m^z]+=1<<(scale-offsets[z])
                return out
            coeff=coefficients(n)
            raw=sum(x.bit_count() for x in coeff.values())
            need=raw-goal
            if need<=0:
                body=leaf('weight');break
            normalizer=sum(lo)
            atoms=Counter()
            for m,c in coeff.items():
                shift=normalizer-scale-sum(lo[i] for i in range(n) if m>>i&1)
                while c:
                    bit=c&-c;c-=bit
                    atoms[shift+bit.bit_length()-1]+=1
            r=need; mass=0
            for e in sorted(atoms,reverse=True):
                z=min(r,atoms[e]);mass+=z<<e;r-=z
                if mass>=(4<<normalizer) or not r:break
            if mass<(4<<normalizer):
                body=leaf('transport');break
            # Transfer the first-rise bound and retain the strongest
            # independent envelope for every prefix. Large steps
            # must carry from the minor's level to the new top bit.
            if j:
                weights=[1]
                for i,q in enumerate(p):
                    physical=lo[i]+int(i>=j)-int(q>=j)
                    cap=weights[-1]+weights[q]
                    if i+1 in (j,n):
                        cap-=physical+1
                    elif hi[i]==lo[i] and physical==0:
                        cap-=1
                    if i+1==j:
                        cap=min(cap,1<<(j-1))
                    if i+1<n and cap>=0:
                        direct=sum(c.bit_count() for c in coefficients(i+1).values())
                        cap=min(cap,direct)
                    weights.append(cap)
                    if cap<=0:break
                if len(weights)<=n or weights[-1]<=goal:
                    body=leaf('first-rise-carry');break
            opts=[i for i in range(n) if lo[i]!=hi[i]]
            if not opts:raise TimeoutError('unresolved-relaxation-point')
            def score(i):
                w=hi[i]-lo[i] if hi[i] is not None else 1000
                if not collision:return w,lo[i],i
                lost=0
                for m,b in coeff.items():
                    if m>>i&1 and (m^(1<<i)) in coeff:
                        a=coeff[m^(1<<i)]
                        lost+=a.bit_count()+b.bit_count()-((a<<lo[i])+b).bit_count()
                return -lost,w,lo[i],i
            i=min(opts,key=score)
            pivot=lo[i] if (hi[i] is None or collision) else (lo[i]+hi[i])//2
            hi1=hi[:];hi1[i]=pivot
            lo2=lo[:];lo2[i]=pivot+1
            body=['split',i,pivot,visit(lo[:],hi1),visit(lo2,hi[:])]
            why['split']+=1
            break
        return [log,body]
    try:
        tree=visit(list(low),[None]*n)
        return dict(status='closed',parents=p,rise=j,groups=ordering,proof=tree,nodes=count,types=dict(why),tail=tail,
                    zero=zero,strict=strict,components=[g for g,_,_ in component_shapes] if component_shapes else [])
    except (TimeoutError,RecursionError) as err:
        return dict(status=str(err),parents=p,rise=j,nodes=count)

def rank(p,j):
    W=[1]
    for i,q in enumerate(p):
        z=W[-1]+W[q]
        if i+1==j:z=min(z,1<<(j-1))
        W.append(z)
    return W[-1]

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--ledger',type=Path,required=True)
    a.add_argument('--count',type=int,default=30)
    a.add_argument('--budget',type=int,default=6000)
    a.add_argument('--collision',action='store_true')
    a.add_argument('--guards',action='store_true')
    a.add_argument('--packet-budget',action='store_true')
    a.add_argument('--offset',type=int,default=0)
    args=a.parse_args()
    budget_engine=None
    if args.packet_budget:
        sys.path.insert(0,str(ROOT/'xilon_packet_budget'))
        from producer import packet_budget as budget_engine
    jobs=sorted(candidates(args.ledger),key=lambda x:(rank(x[1],x[2]),x[0]))
    for ident,p,j in jobs[args.offset:args.offset+args.count]:
        result=certificate(p,j,args.budget,args.collision,args.guards,budget_engine)
        print(json.dumps({'id':ident,**result},separators=(',',':')),flush=True)
