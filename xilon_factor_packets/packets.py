"""Backward mixed-jump packet factorization for the producer."""
def packets(parents):
    def go(t, chosen):
        if not t:
            yield (),chosen
            return
        i=t-1;p=parents[i]
        if p==i:
            for a,s in go(i,chosen):
                yield a+(i,),s
        else:
            yield from go(i,chosen)
            yield from go(p,chosen+(i,))
    return tuple(go(len(parents),()))

def weight_upper(packet_list,lo,hi):
    if len(packet_list)==1 and not packet_list[0][1]:
        # In this case the sole product is the full terminal mass,
        # so the assumed rise supplies its lower binade directly.
        return 1<<(len(packet_list[0][0])-1)
    bound=0
    for factors,_ in packet_list:
        n=d=exact=1
        fixed=0
        for i in factors:
            if hi[i] is not None:
                z=1<<hi[i]
                n*=z+1;d*=z
                if lo[i]==hi[i]:
                    exact*=z+1;fixed+=1
        m=len(factors)
        b=exact.bit_count()<<(m-fixed)
        # n/d is minimum product over the entire box, with infinity
        # contributing 1. Binomial proof supplies the half-weight cap.
        if n>=2*d:
            b=min(b,1<<(m-1))
        bound+=b
    return bound
