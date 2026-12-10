"""Experimental, exact screen for complementary normalized binary phases."""
import argparse,json,sys
from functools import lru_cache
from pathlib import Path
from itertools import product
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_phase'))
import phase_wave
from check_head import chronological_upper_sign,affine_chron_sign,match_monotone
from core_wave import models,scope as engine_scope

@lru_cache(maxsize=1)
def model_register():
    return engine_scope()

@lru_cache(maxsize=256)
def conditions(graph,j):
    n=len(graph);dom=[{0}]
    for a,b in graph:dom.append({len(dom)}|(dom[a]&dom[b]))
    bases=[(j,2),(n,4)];tops=[(j-1,2),(n-1,4)]
    out=[]
    for (u,H),(v,K) in product(bases,tops):
        r=max(dom[u]&dom[v]);m={r:(0,)}
        def poly(k):
            if k not in m:
                a,b=graph[k-1];m[k]=poly(a)+tuple(x|(1<<(k-1)) for x in poly(b))
            return m[k]
        factor=min(K,H)
        out.append((poly(u)*(K//factor),poly(v)*(H//factor)))
    return tuple(out)

def unchecked_pending(p,box):
    stack=[(box[0],box[1],p)]
    while stack:
        lo,hi,node=stack.pop();lo=list(lo);hi=list(hi)
        for upper,u,v,_,_ in node[0]:(hi if upper else lo)[u]=v
        op=node[1]
        if op=='pending':yield lo,hi
        elif isinstance(op,list) and op[0]=='split':
            _,u,v,A,B=op
            h=hi[:];h[u]=v;l=lo[:];l[u]=v+1
            stack.extend(((lo,h,A),(l,hi,B)))

def classify(a,b,D,lo,hi):
    if chronological_upper_sign(a,b,lo,hi)<=0:return 0
    if sum(lo)<=500 and affine_chron_sign(a,b,D,lo,hi)<=0:return 1
    if match_monotone(a,b,D,lo,hi):return 2
    return None

def scan(work):
    totals=[[0]*3 for _ in range(4)];graphs=0;count=0
    for p in sorted(work.glob('*.out')):
        q=json.loads(p.read_bytes())
        if not q['pending']:continue
        g,j=model_register()[q['id']]
        D=models(g,j);graph_count=0;F=conditions(g,j)
        for r in q['grafts']:
            for lo,hi in unchecked_pending(r['proof'],r['box']):
                count+=1
                for t,(a,b) in enumerate(F):
                    style=classify(a,b,D,lo,hi)
                    if style is not None:
                        graph_count+=1;totals[t][style]+=1;break
        graphs+=1
        if graph_count:print(p.stem,graph_count,flush=True)
    print(json.dumps(dict(graphs=graphs,cells=count,hits=totals)))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);scan(a.parse_args().work)
