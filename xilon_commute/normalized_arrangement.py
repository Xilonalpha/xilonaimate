"""One exact affine exponent cell for a reduced addition graph.

The cell scored here is one member of a finite arrangement, not a proof
that all cells for any graph have been inspected.
"""
import argparse
import collections
import json
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'xilon_fraction_state'))
from separation import score_case, safe_cut


class Geometry:
    def __init__(self, parents, rises):
        self.parents = [tuple(sorted(x)) for x in parents]
        self.rises = list(rises)
        self.n = n = len(parents)
        if len(rises)!=n or any(r not in (0,1) for r in rises):
            raise ValueError('bad rise bits')
        if any(not (0<=a<=b<i) for i,(a,b) in enumerate(self.parents,1)):
            raise ValueError('bad ordered DAG')
        self.size=3*n+1
        self.names=[f'd{i}' for i in range(n)]+[f'u{i+1}' for i in range(n)]+[f'v{i+1}' for i in range(n)]
        self.zero=self.constant(0)
        nonlatest = {j for j,(_,q) in enumerate(self.parents) if q!=j}
        self.fixed_d=nonlatest
        self.level=[self.zero]
        self.value=[{self.zero:1}]
        self.comparisons=[]
        for i,((a,b),rise) in enumerate(zip(self.parents,rises),1):
            j=i-1
            d=self.zero if j in self.fixed_d else self.var(j)
            peak=self.add(self.level[j],d)
            self.level.append(self.add(peak,self.constant(rise)))
            u=self.zero if a in self.fixed_d else self.var(n+j)
            v=d if b==j else self.zero if b in self.fixed_d else self.var(2*n+j)
            pa=self.sub(self.add(self.level[a],u),self.level[i])
            pb=self.sub(self.add(self.level[b],v),self.level[i])
            total=collections.Counter()
            total.update(self.translate(self.value[a],pa))
            total.update(self.translate(self.value[b],pb))
            self.value.append(dict(total))
            diff=collections.Counter(self.translate(total,self.constant(rise)))
            diff.subtract(self.value[j])
            self.comparisons.append((f'{i}: order',dict(diff),{1}))
            low=collections.Counter(total);low[self.zero]-=1
            self.comparisons.append((f'{i}: lower',dict(low),{0,1}))
            up=collections.Counter(total);up[self.constant(1)]-=1
            self.comparisons.append((f'{i}: upper',dict(up),{-1}))

    def constant(self, t):
        return (0,)*(self.size-1)+(t,)

    def var(self,k):
        v=[0]*self.size;v[k]=1;return tuple(v)

    @staticmethod
    def add(a,b):
        return tuple(x+y for x,y in zip(a,b))

    @staticmethod
    def sub(a,b):
        return tuple(x-y for x,y in zip(a,b))

    def translate(self,P,shift):
        return {self.add(a,shift):c for a,c in P.items()}

    @staticmethod
    def eval(a,point):
        return a[-1]+sum(x*y for x,y in zip(a[:-1],point))

    def valid_copies(self,point):
        if len(point)!=self.size-1 or any(type(t) is not int or t<0 for t in point):
            return False
        for j,(p,q) in enumerate(self.parents):
            u,v=point[self.n+j],point[2*self.n+j]
            if u>point[p] or v>point[q] or (p==q and u>v):
                return False
            if (q==j and v!=point[j]) or (q!=j and point[j]!=0):
                return False
            if p==q==j and u==v==point[j]:
                return False
        return True

    def _record(self, label,terms,signs,point,general=False):
        inequalities=set()
        # Merge only literally identical affine forms. Sorted ties are safe.
        keys=sorted((e for e,c in terms.items() if c),key=lambda e:(self.eval(e,point),e))
        coeff=[terms[e] for e in keys]
        cut=safe_cut(coeff)
        gaps=[]
        blocks=[[]]
        for j,key in enumerate(keys):
            if j:
                a=keys[j-1]
                expr=self.sub(key,a);gap=self.eval(expr,point)
                if gap<=cut:
                    inequalities.add(('eq',expr,gap));gaps.append(gap)
                else:
                    inequalities.add(('ge',expr,cut+1));gaps.append(None)
                    blocks.append([])
            blocks[-1].append((key,terms[key]))
        sign,weight=score_case(coeff,gaps)
        if general:
            # Positive homogeneous blocks retain the same weight under
            # arbitrary mutual shifts; overlaps can only lower the sum.
            if signs is None:
                inequalities={c for c in inequalities if c[0]=='eq'}
            else:
                masses=[]
                for b in blocks:
                    if b:
                        low=self.eval(b[0][0],point)
                        masses.append(sum(c << (self.eval(e,point)-low) for e,c in b))
                    else:masses.append(0)
                top=next((i for i in range(len(blocks)-1,-1,-1) if masses[i]),-1)
                inequalities=set()
                for b in blocks[max(0,top):]:
                    for (a0,_),(a1,_) in zip(b,b[1:]):
                        expr=self.sub(a1,a0)
                        inequalities.add(('eq',expr,self.eval(expr,point)))
                if top>0:
                    high=blocks[top][0][0]
                    for b in blocks[:top]:
                        for key,_ in b:
                            inequalities.add(('ge',self.sub(high,key),cut+1))
        return inequalities,dict(name=label,sign=sign,weight=weight,
                                 terms=len(keys),long_gaps=gaps.count(None),
                                 valid=sign in signs if signs is not None else True)

    def cell(self,point):
        if not self.valid_copies(point):
            raise ValueError('invalid copy/doubling constraints')
        inequalities=set()
        records=[]
        for label,terms,signs in self.comparisons+[('final: weight',self.value[-1],None)]:
            region,record=self._record(label,terms,signs,point)
            records.append(record)
            inequalities.update(region)
        return dict(inequalities=sorted(inequalities),records=records,
                    valid=all(r['valid'] for r in records),
                    weight=records[-1]['weight'])

    def obstruction(self,point,target=513):
        if not self.valid_copies(point):
            raise ValueError('invalid seed for geometry')
        for label,terms,signs in self.comparisons:
            region,record=self._record(label,terms,signs,point,general=True)
            if not record['valid']:
                return region,record
        region,record=self._record('final: weight',self.value[-1],None,point,general=True)
        return (None if record['weight']>=target else region),record

    @staticmethod
    def _integer(n):
        return str(n) if n>=0 else f'(- {-n})'

    def smt_affine(self,v):
        parts=[self._integer(v[-1])] if v[-1] else []
        for name,c in zip(self.names,v[:-1]):
            if c==1:parts.append(name)
            elif c==-1:parts.append(f'(- {name})')
            elif c:parts.append(f'(* {self._integer(c)} {name})')
        if not parts:return '0'
        return parts[0] if len(parts)==1 else f"(+ {' '.join(parts)})"

    def smt_declare(self):
        return '\n'.join(f'(declare-const {name} Int)' for name in self.names)

    def smt_base(self):
        clauses=[f'(>= {name} 0)' for name in self.names]
        for j,(p,q) in enumerate(self.parents):
            u,v=f'u{j+1}',f'v{j+1}'
            clauses.extend((f'(<= {u} d{p})',f'(<= {v} d{q})'))
            if p==q:
                clauses.append(f'(<= {u} {v})')
                if p==j:
                    clauses.append(f'(not (and (= {u} d{j}) (= {v} d{j})))')
            # Necessary geometric cuts: if the latest source is used,
            # its larger copy is the peak; otherwise the doubling run
            # immediately before this addition must be empty.
            peak=self.add(self.level[j],self.var(j))
            gap0=self.sub(self.sub(peak,self.level[p]),self.var(self.n+j))
            gap1=self.sub(self.sub(peak,self.level[q]),self.var(2*self.n+j))
            clauses.append(f'(>= {self.smt_affine(gap0)} 0)')
            clauses.append(f'(>= {self.smt_affine(gap1)} 0)')
            clauses.append(f'(<= {self.smt_affine(gap1)} {1-self.rises[j]})')
            if q==j:
                clauses.append(f'(= {v} d{j})')
            else:
                clauses.append(f'(= d{j} 0)')
        return self.smt_declare()+'\n'+'\n'.join(f'(assert {c})' for c in clauses)

    def smt_block(self,region):
        cond=[f"({'=' if k=='eq' else '>='} {self.smt_affine(a)} {self._integer(b)})"
              for k,a,b in sorted(region)]
        body=f"(and {' '.join(cond)})" if cond else 'true'
        return f'(assert (not {body}))'

    def contains(self,cell,point):
        if not self.valid_copies(point):
            return False
        for relation,a,b in cell['inequalities']:
            v=self.eval(a,point)
            if (v!=b if relation=='eq' else v<b):
                return False
        return True

    def direct(self,point):
        """Independent arithmetic check, intended for manageable shifts."""
        if not self.valid_copies(point):
            return False,None
        val=[1]
        for j,(p,q) in enumerate(self.parents):
            u,v=point[self.n+j],point[2*self.n+j]
            val.append((val[p]<<u)+(val[q]<<v))
            peak=val[j]<<point[j]
            level=val[-1].bit_length()-1
            if val[-1]<=peak or level!=self.eval(self.level[j+1],point):
                return False,None
        return True,val[-1].bit_count()


def reduce_control(control):
    val=[int(x,16) for x in control['values']]
    assert val[0]==1
    orbit=[(0,0)]
    D=[0];U=[];V=[];E=[];rises=[]
    for i,(a,b) in enumerate(control['parents'],1):
        assert max(a,b)<i and val[a]+val[b]==val[i] and val[i]>val[i-1]
        if a==b==i-1:
            origin,shift=orbit[i-1]
            D[-1]+=1;orbit.append((origin,shift+1))
        else:
            (p,u),(q,v)=sorted((orbit[a],orbit[b]))
            E.append((p,q));U.append(u);V.append(v)
            rises.append(val[i].bit_length()-val[i-1].bit_length())
            orbit.append((len(E),0));D.append(0)
    return Geometry(E,rises),D[:-1]+U+V


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('control',type=Path)
    args=parser.parse_args()
    control=json.loads(args.control.read_text())
    graph,point=reduce_control(control)
    cell=graph.cell(point)
    assert graph.contains(cell,point)
    assert graph.direct(point)==(cell['valid'],cell['weight'])
    # Scale all reduced values while retaining the same graph structure:
    # add extra initial doublings, and shift every use of a root copy.
    # This constructs infinitely many feasible points in the same cell.
    extreme=point.copy();extra=10**9;extreme[0]+=extra
    for j,(a,b) in enumerate(graph.parents):
        if a==0:extreme[graph.n+j]+=extra
        if b==0:extreme[2*graph.n+j]+=extra
    assert graph.contains(cell,extreme)
    print(json.dumps(dict(reduced_additions=graph.n,small_steps=graph.n-sum(graph.rises),
        sign_tests=3*graph.n,linear_conditions=len(cell['inequalities']),valid=cell['valid'],
        weight=cell['weight'],same_cell_after_extra_initial_doublings=extra),indent=2))


if __name__=='__main__':
    main()
