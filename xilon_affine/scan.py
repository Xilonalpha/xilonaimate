"""Experimental QF_LIA refinement via sparse affine supports and carry identities."""
import csv,heapq,json,re,sys,time
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import xilon_joint_levels as z

def val(symbols):
    @lru_cache(None)
    def mask_value(mask):
        if not mask:return 0
        low=mask&-mask
        return symbols[low.bit_length()-1]+mask_value(mask-low)
    return lambda v: mask_value(v[0])+v[1]

def render(a):
    mask,const=a
    elements=[]
    while mask:
        lo=mask&-mask;mask-=lo
        i=(lo.bit_length()-1)//2+1
        elements.append(('y' if (lo.bit_length()-1)%2 else 'x')+str(i))
    if const or not elements:elements.append(str(const))
    return elements[0] if len(elements)==1 else '(+ '+' '.join(elements)+')'

def condition(op,a,b):
    if a==b:return None
    if op=='=' and b<a:a,b=b,a
    return f'({op} {render(a)} {render(b)})'

def implication(guard, value):
    guard=sorted(x for x in guard if x is not None)
    if not guard:return f'(assert {value})'
    return f'(assert (=> (and {" ".join(guard)}) {value}))'

def shift(v,k):
    assert not v[0]&(1<<k)
    return v[0]|1<<k,v[1]

def support(E, model, K):
    values=[model[f'{c}{i}'] for i in range(1,len(E)+1) for c in ('x','y')]
    evaluate=val(values)
    forms=[[(0,0)]]; proof=[set()]; order=[set()]
    derived=set(); top_checked=True
    for i,(p,q) in enumerate(E,1):
        cand=[shift(v,2*(i-1)+delta) for delta,j in enumerate((p,q)) for v in forms[j]]
        heap=[(evaluate(v),v) for v in cand]
        heapq.heapify(heap)
        cur=[]; used=proof[p]|proof[q]
        while heap:
            e,a=heapq.heappop(heap)
            if heap and heap[0][0]==e:
                _,b=heapq.heappop(heap)
                pred=condition('=',a,b)
                if pred is not None:used.add(pred)
                # The identity 2^e+2^e=2^(e+1) is unconditional when exponents coincide.
                v=(a[0],a[1]+1)
                heapq.heappush(heap,(e+1,v))
            else:cur.append((e,a))
        P=[v for e,v in cur]
        sorted_guard={condition('<',a,b) for a,b in zip(P,P[1:])}
        W=len(P); t,f=cur[-1]
        # With collisions fixed, extra carries can only lower the weight further.
        if model[f'h{i}']>W:
            derived.add(implication(used,f'(<= h{i} {W})'))
        top_formula=f'(= l{i} {render(f)})'
        if t!=model[f'l{i}']:
            derived.add(implication(used|sorted_guard,top_formula))
        top_checked &= t==model[f'l{i}']
        if K:
            x=sum(1<<(e-t+K-1) for e,_ in cur if t-e<K)
            if x!=model[f'p{i}']:
                prefix_guard=set()
                for e,v in cur[-K-1:]:
                    if t-e<K:
                        distance=t-e
                        eq=f'(= {render(v)} (- {render(f)} {distance}))'
                        if v!=f:prefix_guard.add(eq)
                    else:
                        prefix_guard.add(f'(<= {render(v)} (- {render(f)} {K}))')
                derived.add(implication(used|sorted_guard|prefix_guard,f'(= p{i} {x})'))
        forms.append(P);proof.append(used);order.append(sorted_guard)
        # Compare lexicographically against the previous peak when there
        # are no reduced rises. A bad concrete ordering needs its own cut.
        A=list(reversed(P)); B=[(evaluate(x)+model[f'd{i-1}'],x) for x in reversed(forms[i-1])]
        now=[evaluate(a) for a in A]
        before=[e for e,a in B]
        if now<=before:
            top_checked=False
            guards=used|sorted_guard|proof[i-1]|order[i-1]
            for a,(e,b) in zip(A,B):
                Eq=evaluate(a)==e
                lhs=render(a);rhs=f'(+ {render(b)} d{i-1})'
                guards.add(f'({"=" if Eq else "<"} {lhs} {rhs})')
                if not Eq:break
            derived.add(implication(guards,'false'))
    return derived,top_checked,len(forms[-1])

def scan(E,b,K=4,rounds=48,timeout=1400,control=False):
    base=z.smt(E,{b,11},513 if not control else 512,K,timeout,False).rsplit('(check-sat)',1)[0]
    # The canonical source symmetry for equal parents fixes a top
    # operand only when that parent is the immediately preceding node.
    base+=''.join(f'(assert (= x{i} d{j}))\n' for i,(j,k) in enumerate(E,1) if j==k==i-1)
    cfg=z.mkcfg();ctx=z.mkctx(cfg);z.delcfg(cfg)
    def ev(s):return z.ev(ctx,s.encode()).decode().strip()
    keys=[f'{p}{i}' for i in range(1,12) for p in (('x','y','l','h','p') if K else ('x','y','l','h'))]+[f'd{i}' for i in range(11)]
    base='(set-option :produce-models true)\n'+base
    known=set();best=0
    try:
        assert ev(base)==''
        for it in range(rounds):
            status=ev('(check-sat)')
            if status!='sat':return status,it,best,base+'\n'.join(sorted(known))+'\n(check-sat)'
            V={k:int(n) for k,n in re.findall(r'\(([a-z]+\d+)\s+(\d+)\)',ev('(get-value ('+' '.join(keys)+'))'))}
            assert set(V)==set(keys)
            derived,valid,W=support(E,V,K)
            if valid:best=max(best,W)
            if valid and W>=512+int(not control):return 'witness',it,best,V
            added=derived-known
            if not added:return 'stalled',it,best,None
            known|=added
            assert ev('\n'.join(sorted(added)))==''
        return 'round_limit',rounds,best,None
    finally:z.delctx(ctx)

def cohort(ledger,csv_path):
    known=set(json.loads(Path(ledger).read_text())['excluded_ids'])
    for row in csv.DictReader(open(csv_path)):
        if row['id'] in known:continue
        raw,b=row['id'].rsplit(':',1)
        E=[sorted(x) for x in json.loads(raw)]
        M=[i for i,(a,c) in enumerate(E,1) if a!=c]
        if len(M)!=3 or any(c!=i-1 for i,(a,c) in enumerate(E,1)) or any(E[i-1][0]>=M[0] for i in M):continue
        yield int(row['index']),int(row['pondere_formala']),E,int(b)+1

def main():
    q=Path(sys.argv[3]);q.mkdir(exist_ok=True)
    rows=list(cohort(*sys.argv[1:3]))
    low=[r for r in rows if r[1]<=576]
    assert len(rows)==1646 and len(low)==403
    start=int(sys.argv[4]); count=int(sys.argv[5])
    results=[]
    for i,_,E,b in low[start:start+count]:
        t=time.monotonic(); s,it,best,w=scan(E,b)
        if s=='unsat':(q/f'{i}.smt2').write_text(w+'\n')
        results.append(dict(index=i,status=s,it=it,best_valid=best,elapsed=round(time.monotonic()-t,2)))
        print(results[-1],flush=True)
    (q/'results.json').write_text(json.dumps(results,indent=2)+'\n')

if __name__=='__main__':main()
