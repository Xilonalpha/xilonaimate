"""Small independent checker for relative-exponent proof trees.

All variables are integers. An affine vector represents a form >= 0.
No solver, float, or exponent cutoff is trusted by this checker.
"""
from collections import Counter
import argparse
import json
from pathlib import Path


class Invalid(ValueError):
    pass


def require(condition,reason):
    if not condition:
        raise Invalid(reason)


def plus(a,b):
    return tuple(x+y for x,y in zip(a,b))


def neg(a):
    return tuple(-x for x in a)


def shift(poly,e):
    return {plus(a,e):c for a,c in poly.items()}


def sum_poly(p,q,sign=1):
    out=Counter(p)
    for a,c in q.items():out[a]+=sign*c
    return {a:c for a,c in out.items() if c}


def block_score(coef,gaps):
    """Independent exact scoring; None means a proven separating gap."""
    require(len(gaps)==max(0,len(coef)-1),'wrong exponent gap count')
    if not coef:return 0,0
    mass=sum(abs(c) for c in coef)
    cut=(mass-1).bit_length() if mass else 0
    current=coef[0];offset=0
    blocks=[]
    for c,g in zip(coef[1:],gaps):
        if g is None:
            blocks.append(current);current=c;offset=0
        else:
            require(type(g) is int and 0<=g<=cut,'bad exact gap')
            offset+=g;current+=c<<offset
    blocks.append(current)
    h=next((x for x in reversed(blocks) if x),0)
    return (h>0)-(h<0), sum(x.bit_count() for x in blocks) if all(c>=0 for c in coef) else None


def concrete_score(weighted):
    flat=sorted((e,c) for e,c in weighted.items() if c)
    coeff=[c for _,c in flat]
    mass=sum(abs(c) for c in coeff)
    cut=(mass-1).bit_length() if mass else 0
    gaps=[b[0]-a[0] for a,b in zip(flat,flat[1:])]
    return block_score(coeff,[g if g<=cut else None for g in gaps])


class Model:
    def __init__(self, parents,rises):
        n=len(parents)
        require(n>=1 and len(rises)==n,'bad reduced graph size')
        require(all(type(r) is int and r in (0,1) for r in rises),'bad rise schedule')
        self.size=3*n+1
        self.n=n
        zero=self.constant(0)
        self.rows={'one':self.constant(1)}
        levels=[zero]
        values=[{zero:1}]
        self.tests={}
        self.gaps=[]
        for j,((p,q),r) in enumerate(zip(parents,rises)):
            require(type(p) is int and type(q) is int and 0<=p<=q<=j,'bad DAG')
            i=j+1
            d,g,h=self.var(j),self.var(n+j),self.var(2*n+j)
            self.gaps.append(g)
            for name,a in [('d',d),('g',g),('h',h)]:
                self.rows[f'{name}{i}:nonnegative']=a
            peak=plus(levels[j],d)
            levels.append(plus(peak,self.constant(r)))
            # The physical copy level is peak-gap. It belongs to its
            # source's doubling block, including both endpoints.
            for name,src,gap in [('g',p,g),('h',q,h)]:
                level=plus(peak,neg(gap))
                self.rows[f'{name}{i}:copy_lower']=plus(level,neg(levels[src]))
                self.rows[f'{name}{i}:copy_upper']=plus(plus(levels[src],self.var(src)),neg(level))
            self.rows[f'{i}:relative_order']=plus(g,neg(h))
            self.rows[f'{i}:newer_within_level']=plus(self.constant(1-r),neg(h))
            if q==j:
                self.rows[f'{i}:latest_is_peak']=neg(h)
                h=zero
                if p==q:
                    self.rows[f'{i}:not_removed_double']=plus(g,self.constant(-1))
            else:
                self.rows[f'{i}:nonlatest_no_prior_doubling']=neg(d)
            pa=plus(neg(g),self.constant(-r))
            pb=plus(neg(h),self.constant(-r))
            total=sum_poly(shift(values[p],pa),shift(values[q],pb))
            values.append(total)
            self.tests[f'{i}:order']=(sum_poly(shift(total,self.constant(r)),values[j],-1),True)
            self.tests[f'{i}:lower']=(sum_poly(total,{zero:1},-1),False)
            self.tests[f'{i}:upper']=(sum_poly({self.constant(1):1},total,-1),True)
        self.target=values[-1]

    def constant(self,c):
        return (0,)*(self.size-1)+(c,)

    def var(self,k):
        a=[0]*self.size;a[k]=1;return tuple(a)

    def vector(self,a):
        require(isinstance(a,list) and len(a)==self.size and all(type(x) is int for x in a),'bad affine vector')
        return tuple(a)


def derive(model, rows, proof):
    row=[0]*model.size
    require(isinstance(proof,dict),'missing linear derivation')
    for item in proof.get('sum',[]):
        require(isinstance(item,list) and len(item)==2,'bad combination term')
        name,m=item
        require(name in rows and type(m) is int and m>=0,'unavailable row or negative multiplier')
        row=[x+m*y for x,y in zip(row,rows[name])]
    d=proof.get('divide',1)
    require(type(d) is int and d>0,'bad integer rounding divisor')
    require(all(x%d==0 for x in row[:-1]),'variable coefficients not divisible')
    return tuple(x//d for x in row)


def check_derivation(model,rows,proof,target):
    actual=derive(model,rows,proof)
    require(actual==target,'derived row differs from required bound')


def check_tree(model,node,rows,target,stats):
    stats['nodes']+=1
    kind=node.get('kind')
    if kind=='split':
        label=node['label']
        require(type(label) is str and label not in rows,'branch label collides')
        a=model.vector(node['form'])
        check_tree(model,node['yes'],{**rows,label:a},target,stats)
        check_tree(model,node['no'],{**rows,label:plus(neg(a),model.constant(-1))},target,stats)
        return
    if kind=='contradiction':
        a=derive(model,rows,node['proof'])
        require(all(t==0 for t in a[:-1]) and a[-1]<0,'not a contradiction')
    elif kind=='sign-envelope':
        poly,strict=model.tests[node['test']]
        provided={}
        for record in node['terms']:
            e=model.vector(record['exponent'])
            require(e in poly and e not in provided,'missing or duplicate exponent')
            b=record['bound'];require(type(b) is int,'non-integer exponent bound')
            c=poly[e]
            rhs=plus(model.constant(b),neg(e)) if c>0 else plus(e,model.constant(-b))
            check_derivation(model,rows,record['proof'],rhs)
            provided[e]=b
        require(set(provided)==set(poly),'uncovered sign monomial')
        envelope=Counter()
        for e,c in poly.items():envelope[provided[e]]+=c
        sign,_=concrete_score(envelope)
        require(sign<0 or (strict and sign==0),'sign envelope does not reject')
    elif kind=='block-score':
        if node['test']=='target':
            poly=model.target;strict=False
        else:
            poly,strict=model.tests[node['test']]
        order=[model.vector(v) for v in node['order']]
        require(len(order)==len(poly) and set(order)==set(poly),'order is not a permutation of all terms')
        coeff=[poly[e] for e in order]
        mass=sum(abs(c) for c in coeff)
        cut=(mass-1).bit_length() if mass else 0
        gaps=[]
        require(len(node['gaps'])==max(0,len(order)-1),'gap proof count mismatch')
        for ea,eb,record in zip(order,order[1:],node['gaps']):
            delta=plus(eb,neg(ea))
            g=record['value'];gaps.append(g)
            if g is None:
                check_derivation(model,rows,record['lower'],plus(delta,model.constant(-cut-1)))
            else:
                require(type(g) is int and 0<=g<=cut,'exact gap past cut')
                bound=plus(delta,model.constant(-g))
                check_derivation(model,rows,record['lower'],bound)
                check_derivation(model,rows,record['upper'],neg(bound))
        sign,weight=block_score(coeff,gaps)
        if node['test']=='target':
            require(weight is not None and weight<target,'target bound not proved')
        else:
            require(sign<0 or (strict and sign==0),'exact sign does not reject')
    else:
        raise Invalid('unknown proof node')
    stats['leaves']+=1
    stats[kind]+=1


def verify(cert):
    require(cert.get('schema')=='xilon.relative-exponent-tree.v1','unknown schema')
    model=Model(cert['parents'],cert['rises'])
    target=cert['target']
    require(type(target) is int and target>=1,'invalid weight target')
    stats=Counter()
    check_tree(model,cert['tree'],model.rows,target,stats)
    return {'verified':True,'target':target,'reduced_steps':model.n,
            'small_steps':model.n-sum(cert['rises']),**dict(stats)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('certificate',type=Path)
    args=parser.parse_args()
    print(json.dumps(verify(json.loads(args.certificate.read_text())),sort_keys=True))


if __name__=='__main__':
    main()
