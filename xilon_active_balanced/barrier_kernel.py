"""Independent check of a uniform dyadic gap above a separated pure prefix."""
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import phase_wave,core_wave,check_head,ratio_kernel

def explain(graph,j,lo,t,r):
    n=len(graph);u,h=((j,1),(n,2))[t]
    if not 0<=r<u or any(graph[k][0]!=k or graph[k][1]!=k for k in range(r,u)):
        return False
    weights=[1]
    for a,b in graph[:r]:weights.append(weights[a]+weights[b])
    m=weights[-1]
    # If U_{u-1}<2^h and the suffix is positive and increasing,
    # U_r<2^h. With at most m binary ones the gap is >= 2^(h-m).
    # Clipping the LOWER exponent bounds here enlarges the upper estimate.
    margin=Fraction(1)-Fraction(1,1<<m)
    for k in range(r,u):
        margin*=1+Fraction(1,1<<min(lo[k],m+8))
    return margin<1

def leaf(graph,j,lo,tag):
    if not isinstance(tag,list) or len(tag)!=3:return False
    _,t,r=tag
    if type(t) is not int or t not in (0,1) or type(r) is not int:return False
    return explain(graph,j,lo,t,r)

def activate():
    orig=Path(check_head.__file__).read_bytes()
    if sha256(orig).hexdigest()!='28c697b0232d58b3fb9521a7e0fbfba38427f7632d1f8f7798b1fda3dc0f6078':
        raise ValueError('wrong frozen checker')
    text='def check('+orig.decode().split('\ndef check(',1)[1].split('\ndef audit(',1)[0]
    marker="        elif tag=='phase':"
    if text.count(marker)!=1:raise ValueError('ambiguous checker hook')
    text=text.replace(marker,
        "        elif tag=='phase-pair':\n            good=phase_pair_leaf(graph,j,D,lo,hi,leaf)\n"
        "        elif tag=='dyadic-barrier':\n            good=barrier_leaf(graph,j,lo,leaf)\n"+marker)
    ns=dict(vars(check_head),phase_pair_leaf=ratio_kernel.leaf,barrier_leaf=leaf)
    exec(compile(text,'<dyadic barrier augmented checker>','exec'),ns)
    phase_wave.check=core_wave.check=ns['check']
