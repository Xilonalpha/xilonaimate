"""Build the small independent certificate, without any SMT solver."""
from collections import Counter
import json
from pathlib import Path
from check import Model,plus,neg,verify


def make_pilot():
    parents=[[0,0],[1,1]];rises=[0,1]
    model=Model(parents,rises)
    def affine(g1,g2,c):
        return (*([0]*2),g1,g2,0,0,c)

    def proof(a,lower,upper):
        coeff=[a[2],a[3]]
        if a!=affine(*coeff,a[-1]):raise ValueError('not a form of the two gaps')
        rows=[];constant=a[-1]
        for j,k in enumerate(coeff):
            if k>0:
                name,value=lower[j];rows.append([name,k]);constant+=k*value
            if k<0:
                name,value=upper[j];rows.append([name,-k]);constant+=k*value
        if constant<0:raise ValueError('bound not implied')
        if constant:rows.append(['one',constant])
        return {'sum':rows}

    def signleaf(L):
        terms=[]
        poly,strict=model.tests['2:lower']
        for e,c in sorted(poly.items()):
            # Positive terms are nonincreasing in both gaps. The
            # solitary negative term is constant.
            bound=e[-1]+e[2]*L[0][1]+e[3]*L[1][1]
            form=plus(model.constant(bound),neg(e))
            if c<0:form=neg(form)
            terms.append(dict(exponent=list(e),bound=bound,proof=proof(form,L,[None,None])))
        return dict(kind='sign-envelope',test='2:lower',terms=terms)

    L=[('1:not_removed_double',1),('2:not_removed_double',1)]
    L1=[('cut-g1',2),L[1]]
    L2=[L[0],('cut-g2',2)]
    U=[('cut-g1',1),('cut-g2',1)]
    evaluate=lambda e:e[-1]+e[2]+e[3]
    order=sorted(model.target,key=lambda e:(evaluate(e),e))
    gaps=[]
    for a,b in zip(order,order[1:]):
        gap=evaluate(b)-evaluate(a)
        delta=plus(plus(b,neg(a)),model.constant(-gap))
        gaps.append(dict(value=gap,lower=proof(delta,L,U),upper=proof(neg(delta),L,U)))
    leaf=dict(kind='block-score',test='target',order=[list(x) for x in order],gaps=gaps)
    tree=dict(kind='split',label='cut-g1',form=list(affine(1,0,-2)),yes=signleaf(L1),
              no=dict(kind='split',label='cut-g2',form=list(affine(0,1,-2)),yes=signleaf(L2),no=leaf))
    return dict(schema='xilon.relative-exponent-tree.v1',parents=parents,rises=rises,target=3,tree=tree)


if __name__=='__main__':
    c=make_pilot()
    print(json.dumps(verify(c),sort_keys=True))
    Path(__file__).with_name('pilot_certificate.json').write_text(json.dumps(c,indent=2)+'\n')
