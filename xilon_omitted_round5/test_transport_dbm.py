"""Regression for the mantissa proof kernel using real integer chains."""
import screen5,random
import phase_wave
from dbm_replay import activate_dbm
from transport_dbm import project as box,dbm_empty as empty

def test(seeds=12000):
    rng=random.Random(1371);checked=0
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
            x.append(sum(d[q:])-c);e.append(a.bit_length()-V[-1].bit_length());g.append((p,q))
            d.append(0);R.append((len(d)-1,0));V.append(a)
            if len(g)>=11:break
        j=[i+1 for i,t in enumerate(e) if t]
        if len(j)!=2 or j[1]!=len(g):continue
        L=[max(0,z-rng.randrange(5)) for z in x]
        H=[z+rng.randrange(5) if rng.randrange(2) else None for z in x]
        b=box(g,j[0],L,H);assert b is not None
        assert all(t<=z and (u is None or z<=u) for t,z,u in zip(b[0],x,b[1]))
        checked+=1
    from mantissa_grid import box as previous
    t=((0,0),(1,1),(2,2),(3,3),(4,4),(5,3),(5,5),(7,6),(8,7),(9,9))
    L=[0,0,1,0,0,0,2,0,0,0]
    H=[None,None,None,2,None,1,None,None,0,None]
    assert previous(t,8,L,H) is not None
    assert empty(t,8,L,H)
    activate_dbm()
    g=((0,0),(1,1),(2,2))
    assert empty(g,2,[10,10,10],[None,None,None])
    assert phase_wave.check(g,2,3,[[],'transport-dbm-empty'],raw=[],initial_box=([10,10,10],[None,None,None]))['transport-dbm-empty']==1
    h=((0,0),(1,1),(2,2),(3,3))
    assert box(h,2,[1]*4,[None]*4) is not None
    try:phase_wave.check(h,2,4,[[[0,0,500,12,0]],'transport-dbm-empty'],raw=[],initial_box=([1]*4,[None]*4))
    except ValueError:pass
    else:raise ValueError('bad cut accepted')
    print(dict(chains=seeds,two_rise_heads=checked))
if __name__=='__main__':test()
