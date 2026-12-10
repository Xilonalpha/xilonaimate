"""Replay separated lifts of the base witness, and each eligible inverse."""
from replay import replay_chain

BASE = ([1,2,4,5,10,20,40,80,160,165,330,495,575],
        [[0,0],[1,1],[0,2],[3,3],[4,4],[5,5],[6,6],[7,7],
         [3,8],[9,9],[9,10],[7,11]])


def lift(vals, parents, h):
    assert h>=vals[-1].bit_length()
    f=(1<<h)+1
    out=[1<<i for i in range(h+1)]+[f*v for v in vals]
    refs=[[i,i] for i in range(h)]+[[0,h]]
    refs.extend([p+h+1,q+h+1] for p,q in parents)
    return out,refs


def remove(vals, parents, k):
    p,q=sorted(parents[k-1])
    assert vals[q]%vals[p]==0
    f=vals[k]//vals[p]
    assert vals[p]*f==vals[k] and (f-1).bit_count()==1
    h=(f-1).bit_length()-1
    assert vals[-1]%f==0 and h>=(vals[-1]//f).bit_length()
    out,refs=vals[:p+1],parents[:p]
    idx={k:p}
    for i in range(k+1,len(vals)):
        u,v=parents[i-1]
        assert vals[i]%f==0
        refs.append([idx[u],idx[v]])
        idx[i]=len(out)
        out.append(vals[i]//f)
    return out,refs


def verify(vals, parents, t):
    ck=replay_chain(vals,parents)
    phases=[i+1-v.bit_length() for i,v in enumerate(vals)]
    j,i=sorted(parents[-1])
    assert (phases[-1],phases[i],phases[j])==(t,t,t-2)
    assert ck["s"]==t and ck["f"]==t+1
    assert vals[i].bit_length()-vals[j].bit_length()==2
    assert vals[-1].bit_count()==7*(1<<(t-3))


if __name__=="__main__":
    vals,ps=BASE
    inverses=0
    for t in range(3,13):
        verify(vals,ps,t)
        n=1<<(t-3)
        closed=((1<<(10*n))-1)//1023
        assert vals[-1]==575*closed
        v,p=vals,ps
        for tt in range(t,3,-1):
            k=next(i for i in range(1,len(v)-1)
                   if v[i].bit_length()==v[i-1].bit_length())
            v,p=remove(v,p,k)
            verify(v,p,tt-1)
            inverses+=1
        assert (v,p)==BASE
        vals,ps=lift(vals,ps,vals[-1].bit_length())
    print(f"10 labelled witnesses, {inverses} inverse replays, phases 3 through 12")
