from collections import Counter
from time import monotonic

def audit(s, timeout=12):
    start=monotonic(); stats=Counter(); roots=0; max_m=0; max_exp=0
    m=s
    while 3**m >= 2**(2*m-s):
        d=m-s; roots+=1; max_m=m
        def visit(p,R,k,lo):
            nonlocal max_exp
            stats['nodes']+=1
            if stats['nodes']%1024==0 and monotonic()-start>timeout: raise TimeoutError
            q=m-k
            if p.bit_count()<<q <= 1<<s:
                stats['weight']+=1;return
            if p >= 1<<(R+d+1):
                stats['upper']+=1;return
            if q==0:
                if p>=1<<(R+d): raise ArithmeticError((s,m,p,R))
                stats['below']+=1;return
            # If prefix already meets the lower threshold, unbounded next exponents cannot
            # be removed by this test. Never silently omit such a branch.
            if p>=1<<(R+d): raise RuntimeError(('unclosed tail',s,m,p,R,k,lo))
            t=lo
            while p*((1<<t)+1)**q >= 1<<(R+d+t*q):
                max_exp=max(max_exp,t)
                visit(p*((1<<t)+1),R+t,k+1,t)
                t+=1
            stats['branch']+=1
        visit(1,0,0,1)
        m+=1
    return {'s':s,'max_m':max_m,'roots':roots,'max_exp':max_exp,**stats,'seconds':round(monotonic()-start,5)}

if __name__=='__main__':
    import sys
    for s in range(int(sys.argv[1]) if len(sys.argv)>1 else 0,int(sys.argv[2]) if len(sys.argv)>2 else 13):
        try: print(audit(s),flush=True)
        except (RuntimeError,TimeoutError,ArithmeticError) as e: print(s,'UNRESOLVED',repr(e),flush=True);break
