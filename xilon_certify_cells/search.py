"""Generate (never trust) exact certificates for the XILONAI proof kernel."""
import argparse
import csv
from fractions import Fraction
import json
from math import lcm
from pathlib import Path
import sys
import warnings

HOME = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HOME / x) for x in ('xilon_proof_kernel', 'xilon_commute')]
from check import Model, derive, neg, plus, block_score, verify
from cell_pilot import Z3

from numpy import array
from scipy.optimize import linprog


def proof_for(model, rows, goal):
    if goal == model.constant(goal[-1]) and goal[-1] >= 0:
        return {'sum': [['one', goal[-1]]] if goal[-1] else []}
    index = {v: k for k,v in rows.items()}
    if goal in index:
        return {'sum': [[index[goal], 1]]}
    for slack in range(1, 4):
        stronger = plus(goal,model.constant(-slack))
        if stronger in index:
            return {'sum': [[index[stronger], 1], ['one', slack]]}
    # Floating point only proposes rational multipliers. Exact replay below
    # discards every proposal not deriving precisely the requested row.
    names = list(rows)
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        opt = linprog([1]*len(names), A_eq=array(list(rows.values()), dtype=float).T,
                      b_eq=array(goal, dtype=float), bounds=(0, None), method='highs',
                      options={'threads':1})
    if not opt.success:
        return None
    rates = [Fraction(float(t)).limit_denominator(10000) for t in opt.x]
    if min(rates)<0:
        return None
    divisor = lcm(*(r.denominator for r in rates))
    p = {'sum': [[k,int(r*divisor)] for k,r in zip(names,rates) if r],
         'divide': divisor}
    return p if derive(model,rows,p)==goal else None


class Unresolved(Exception):
    pass


def search(parents, rises, target, budget):
    model=Model(parents,rises)
    names=[f'x{i}' for i in range(model.size-1)]
    solver=Z3(names)
    serial=0
    tests=list(model.tests.items()) + [('target',(model.target,False))]
    stats={'visited':0, 'deepest':0}
    one=model.constant(1)

    def form(a):
        parts=[f'(* {t} {x})' for x,t in zip(names,a[:-1]) if t]
        return f"(+ {a[-1]} {' '.join(parts)})" if parts else str(a[-1])

    def stmt(rows):
        return '\n'.join(
            f'(assert (>= {form(a)} 0))' for a in rows.values())

    solver.add("\n".join(f"(declare-const {n} Int)" for n in names)+"\n(assert true)")

    # One fresh solver for the search, with push/pop to isolate branches.
    ptr = __import__('ctypes').c_void_p
    push = solver.lib.Z3_solver_push; push.argtypes=[ptr,ptr]; push.restype=None
    pop = solver.lib.Z3_solver_pop; pop.argtypes=[ptr,ptr,__import__('ctypes').c_uint]; pop.restype=None

    def go(rows,depth):
        nonlocal serial
        stats['visited']+=1
        stats['deepest']=max(stats['deepest'],depth)
        if stats['visited']>budget:
            raise Unresolved('node_budget')
        push(solver.ctx,solver.solver)
        try:
            solver.add(stmt(rows))
            status, point=solver.solve()
        finally:
            pop(solver.ctx,solver.solver,1)
        if status==-1:
            p=proof_for(model,rows,neg(one))
            if p is None:
                raise Unresolved('integer_infeasibility_without_certificate')
            return {'kind':'contradiction','proof':p}
        if status!=1:
            raise Unresolved('solver_unknown')

        def ev(a):
            return sum(x*t for x,t in zip(point,a))+a[-1]
        assert all(ev(row)>=0 for row in rows.values())
        memo={}
        def p(a):
            if a not in memo:
                memo[a]=proof_for(model,rows,a)
            return memo[a]

        def candidate_block(label, poly):
            order=sorted(poly,key=lambda a:(ev(a),a))
            coef=[poly[a] for a in order]
            cut=(sum(abs(c) for c in coef)-1).bit_length() if coef else 0
            exact=[]
            for a,b in zip(order,order[1:]):
                delta=plus(b,neg(a)); gap=ev(delta)
                exact.append((delta,gap if gap<=cut else None))
            return order, coef, cut, exact

        for label,(poly,strict) in tests:
            order,coef,cut,parts=candidate_block(label,poly)
            sign,w=block_score(coef,[g for _,g in parts])
            rejects=(w<target) if label=='target' else sign<0 or (strict and sign==0)
            if not rejects:
                continue
            # A fixed sign under monotone exponent bounds can cover a larger
            # region than a full relative ordering; try it first.
            if label!='target':
                bounds=[]
                for e in order:
                    b=ev(e)
                    f=plus(e,model.constant(-b))
                    der=p(neg(f) if poly[e]>0 else f)
                    if der is None:
                        break
                    bounds.append({'exponent':list(e),'bound':b,'proof':der})
                else:
                    return {'kind':'sign-envelope','test':label,'terms':bounds}
            gaps=[]
            split=None
            for delta,g in parts:
                lo=plus(delta,model.constant(-g if g is not None else -cut-1))
                lp=p(lo)
                if lp is None:
                    split=lo
                    break
                record={'value':g,'lower':lp}
                if g is not None:
                    hi=neg(lo); hp=p(hi)
                    if hp is None:
                        split=hi
                        break
                    record['upper']=hp
                gaps.append(record)
            if split is None:
                return {'kind':'block-score','test':label,
                        'order':[list(a) for a in order],'gaps':gaps}
            # Zero-width witnesses can lead to deep trees.  Explore the
            # witness side first, then its compulsory complementary side.
            serial+=1
            name=f'cell-{serial}'
            yes=go({**rows,name:split},depth+1)
            no=go({**rows,name:plus(neg(split),neg(one))},depth+1)
            return {'kind':'split','label':name,'form':list(split),'yes':yes,'no':no}

        raise Unresolved('arithmetic_candidate')

    try:
        try:
            tree=go(model.rows,0)
        except Unresolved as e:
            return None, {**stats,'status':str(e)}
        cert={'schema':'xilon.relative-exponent-tree.v1','parents':parents,
              'rises':rises,'target':target,'tree':tree}
        receipt=verify(cert)
        return cert, {**stats,'status':'verified', 'receipt':receipt}
    finally:
        solver.close()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ledger',type=Path)
    parser.add_argument('--count',type=int,default=5)
    parser.add_argument('--budget',type=int,default=100)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.ledger:
        with args.ledger.open() as f:
            jobs=[]
            for row in csv.DictReader(f):
                if row['statut']=='EXCLUS':
                    continue
                edge, b=row['id'].rsplit(':',1)
                edge=[sorted(pair) for pair in json.loads(edge)]
                rises=[int(i in {int(b)+1,len(edge)}) for i in range(1,len(edge)+1)]
                jobs.append((row['id'],edge,rises,513))
                if len(jobs)==args.count:
                    break
    else:
        jobs=[('one_pure_rise',[[0,0]],[1],1),
              ('two_pure_one_rise',[[0,0],[1,1]],[0,1],3),
              ('three_pure_two_rises',[[0,0],[1,1],[2,2]],[0,1,1],3)]
    for j,(label,parents,rises,target) in enumerate(jobs):
        cert, entry=search(parents,rises,target,args.budget)
        print(json.dumps({'id':label,'target':target,**entry},sort_keys=True),flush=True)
        if cert and args.out:
            args.out.mkdir(exist_ok=True,parents=True)
            (args.out/f'certificate-{j}.json').write_text(json.dumps(cert,sort_keys=True,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
