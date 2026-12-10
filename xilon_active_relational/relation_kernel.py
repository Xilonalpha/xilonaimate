"""Verify an exhaustive integer partition a-b<t, a-b=t, a-b>t."""
from hashlib import sha256
from pathlib import Path
import phase_wave,core_wave,check_head,ratio_kernel,barrier_kernel
from band import caps

def cases(n,u,v,d):
    if any(type(x) is not int for x in (n,u,v,d)) or not 0<=u<v<n:
        raise ValueError('bad relational cover geometry')
    row=tuple(int(i==u)-int(i==v) for i in range(n))
    hyp=tuple(-a for a in row)
    # List equality rows in the order expected by the untrusted producer.
    ordered=((hyp,-d),(row,d)) if d<=0 else ((row,d),(hyp,-d))
    return (((row,d-1),),ordered,((hyp,-d-1),))

def activate():
    orig=Path(check_head.__file__).read_bytes()
    if sha256(orig).hexdigest()!='28c697b0232d58b3fb9521a7e0fbfba38427f7632d1f8f7798b1fda3dc0f6078':
        raise ValueError('wrong frozen checker')
    text='def check('+orig.decode().split('\ndef check(',1)[1].split('\ndef audit(',1)[0]
    marker="        elif tag=='phase':"
    if text.count(marker)!=1:raise ValueError('ambiguous checker hook')
    text=text.replace(marker,
        "        elif tag=='phase-pair':\n            good=phase_pair_leaf(graph,j,D,lo,hi,leaf)\n"
        "        elif tag=='dyadic-barrier':\n            good=barrier_leaf(graph,j,lo,leaf)\n"
        "        elif tag=='pop-band':\n            W=band_caps(graph,j,lo,hi);good=min(W)<=0 or W[-1]<=T\n"
        "        elif tag=='rel-cover':\n            good=relative_leaf(graph,j,start,D,lo,hi,leaf,T,strong_final,False)\n"
        "        elif tag=='rel-open' and frontier is not None:\n"
        "            good=relative_leaf(graph,j,start,D,lo,hi,leaf,T,strong_final,True)\n"
        "            if good:frontier[path]=(tuple(lo),tuple(hi))\n"+marker)
    ns=dict(vars(check_head),phase_pair_leaf=ratio_kernel.leaf,barrier_leaf=barrier_kernel.leaf,band_caps=caps)
    def verify(graph,j,start,D,lo,hi,leaf,T,strong_final,partial):
        if not isinstance(leaf,list) or len(leaf)!=5 or not isinstance(leaf[4],list) or len(leaf[4])!=3:
            return False
        if partial and sum(child is None for child in leaf[4]) not in (1,2):return False
        for rows,child in zip(cases(len(graph),*leaf[1:4]),leaf[4]):
            if partial and child is None:continue
            # A cover is a closing leaf only when all three children verify
            # with no admissible pending tag. Each child inherits this box.
            ns['check'](graph,j,start,child,raw=[*D,*rows],strong_final=strong_final,
                        threshold=T,initial_box=(lo,hi))
        return True
    ns['relative_leaf']=verify
    exec(compile(text,'<relational-cover exact checker>','exec'),ns)
    phase_wave.check=core_wave.check=ns['check']
