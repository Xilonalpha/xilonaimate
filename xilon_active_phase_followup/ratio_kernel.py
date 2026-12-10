"""Install an exact guard for K U_lower <= H U_upper, H and K phase thresholds."""
import hashlib
from functools import lru_cache
from pathlib import Path
import phase_wave
import core_wave
import check_head

@lru_cache(maxsize=256)
def operands(graph,j,t):
    n=len(graph)
    u,H=((j,2),(n,4))[t//2]
    v,K=((j-1,2),(n-1,4))[t%2]
    # Reconstruct the factor independently: deleting the chosen vertex must
    # disconnect both operands from the original source.
    for r in range(min(u,v),-1,-1):
        reach=[r!=0]
        for k,(a,b) in enumerate(graph,1):reach.append(k!=r and (reach[a] or reach[b]))
        if not (reach[u] or reach[v]):break
    P=[None]*r+[(0,)]
    for k in range(r+1,max(u,v)+1):
        a,b=graph[k-1]
        P.append(None if P[a] is None or P[b] is None else P[a]+tuple(m|(1<<(k-1)) for m in P[b]))
    assert P[u] is not None and P[v] is not None
    d=min(H,K)
    return P[u]*(K//d),P[v]*(H//d)

def leaf(graph,j,D,lo,hi,tag):
    if not isinstance(tag,list) or len(tag)!=3:return False
    _,t,how=tag
    if type(t) is not int or not 0<=t<4 or type(how) is not int or not 0<=how<3:return False
    A,B=operands(tuple(map(tuple,graph)),j,t)
    if how==0:return check_head.chronological_upper_sign(A,B,lo,hi)<=0
    if how==1:return check_head.affine_chron_sign(A,B,D,lo,hi)<=0
    return check_head.match_monotone(A,B,D,lo,hi)

def activate():
    orig=Path(check_head.__file__).read_bytes()
    if hashlib.sha256(orig).hexdigest()!='28c697b0232d58b3fb9521a7e0fbfba38427f7632d1f8f7798b1fda3dc0f6078':
        raise ValueError('wrong frozen checker')
    text=orig.decode().split('\ndef check(',1)[1].split('\ndef audit(',1)[0]
    text='def check('+text
    marker="        elif tag=='phase':"
    if text.count(marker)!=1:raise ValueError('ambiguous kernel hook')
    text=text.replace(marker,"        elif tag=='phase-pair':\n            good=phase_pair_leaf(graph,j,D,lo,hi,leaf)\n"+marker)
    ns=dict(vars(check_head),phase_pair_leaf=leaf)
    exec(compile(text,'<phase pair augmented kernel>','exec'),ns)
    # This function has its own globals; the 80-bit prefix routine itself
    # runs in the frozen module's namespace set by the normal replay path.
    phase_wave.check=core_wave.check=ns['check']
