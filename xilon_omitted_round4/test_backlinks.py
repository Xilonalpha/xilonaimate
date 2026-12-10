"""Cross-check projection on actual unbounded-style integer addition chains."""
import random
import screen4
from backwards import backlinks
from copy_windows import projected,short_cycles,cyclic,phase_caps,fixedpoint

def test(seeds=12000):
    rng=random.Random(1371);chains=0;closed=0
    for _ in range(seeds):
        V=[1];R=[(0,0)];d=[0];g=[];e=[];x=[]
        for i in range(24):
            if rng.randrange(3)==0 or len(V)<2:u=v=len(V)-1
            else:
                opts=[(u,v) for u in range(len(V)) for v in range(u+1)
                      if V[u]+V[v]>V[-1]]
                u,v=rng.choice(opts)
            a=V[u]+V[v]
            if a==2*V[-1]:
                d[-1]+=1;R.append((len(d)-1,d[-1]));V.append(a);continue
            p,b=R[u];q,c=R[v]
            if b!=d[p]:raise ValueError('major not the peak')
            z=sum(d[q:])-c
            x.append(z);e.append(a.bit_length()-V[-1].bit_length());g.append((p,q))
            d.append(0);R.append((len(d)-1,0));V.append(a)
            if len(g)>=11:break
        g=tuple(g);chains+=1
        D=short_cycles(g);assert D==short_cycles(g,True)
        assert all(sum(a*b for a,b in zip(row,x))<=u for row,u in D)
        rise=[i+1 for i,b in enumerate(e) if b]
        if len(rise)==2 and rise[1]==len(g):
            j=rise[0];D=cyclic(g,j)
            assert dict(D)==dict(cyclic(g,j,True))
            assert all(sum(a*b for a,b in zip(row,x))<=u for row,u in D)
            D=phase_caps(g,j)
            assert dict(D)==dict(phase_caps(g,j,True))
            assert all(sum(a*b for a,b in zip(row,x))<=u for row,u in D)
            D=fixedpoint(g,j)
            assert dict(D)==dict(fixedpoint(g,j,True))
            assert all(sum(a*b for a,b in zip(row,x))<=u for row,u in D)
            D=backlinks(g,j)
            assert dict(D)==dict(backlinks(g,j,True))
            assert all(sum(a*b for a,b in zip(row,x))<=u for row,u in D)
            D=backlinks(g,j,False,True)
            assert dict(D)==dict(backlinks(g,j,True,True))
            assert all(sum(a*b for a,b in zip(row,x))<=u for row,u in D)
            closed+=1
    print(dict(chains=chains,two_rise_heads=closed))
if __name__=='__main__':test()
