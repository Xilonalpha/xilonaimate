"""Find diagnostic witnesses in relaxed cells; never issues proof credit."""
import hashlib,json,random,sys
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'xilon_active_complement'))
import round14
from round20 import prepare
from propose import front
from core_wave import models
from ratio_screen import model_register

def run(i):
 h=hashlib.sha256(i.encode()).hexdigest()
 p=P/'xilon_active_phase'/'work'/(h+'.parent')
 z=prepare(p);g,j=model_register()[i];n=len(g)
 D=[([(k,c) for k,c in enumerate(row) if c],rhs) for row,rhs in models(g,j)]
 F=[(L,H) for r in z['grafts'] for _,L,H in front(r)]
 rng=random.Random(int(h[:16],16));best=(0,None)
 def data(X):
    shift=sum(X)
    u=1<<shift;A=[u]
    for k,(a,b) in enumerate(g):A.append(A[a]+(A[b]>>X[k]))
    if any(A[k]>=A[k+1] for k in range(n)):return
    if not (A[j-1]<u*2<=A[j] and A[n-1]<u*4<=A[n]):return
    if any(sum(c*X[k] for k,c in q)>b for q,b in D):return
    return A[-1].bit_count()
 for L,H in F:
    hi=[min(512,v if v is not None else max(l+200,250)) for l,v in zip(L,H)]
    for _ in range(max(5000,35000//len(F))):
        x=[min(b,a+int(rng.expovariate(rng.choice((0.05,0.2,0.5,1.2))))) for a,b in zip(L,hi)]
        w=data(x)
        if w and w>best[0]:best=w,x
    if best[1] and all(a<=v<=b for a,v,b in zip(L,best[1],hi)):
     for wv in range(10):
        last=best[0]
        for _ in range(1200):
            x=best[1][:]
            for k in rng.sample(range(n),rng.choice((1,1,1,2,3))):
                x[k]=rng.choice((max(L[k],min(hi[k],x[k]+rng.randint(-5,5))),rng.randint(L[k],hi[k])))
            w=data(x)
            if w and w>best[0]:best=w,x
        if best[0]==last:break
 print(h,i,best,flush=True)
if __name__=='__main__':
    S=json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']
    with ProcessPoolExecutor(max_workers=4) as e:list(e.map(run,S))
