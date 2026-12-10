"""Check the label distinctions used in PRIORITY_AUDIT.md."""
from collections import Counter
import json


def verify(values, parents):
    phases = [i+1-v.bit_length() for i,v in enumerate(values)]
    first = None
    for i,(p,q) in enumerate(parents,1):
        assert max(p,q)<i and values[i-1]<values[i]
        assert values[i]==values[p]+values[q]
        d=values[i].bit_length()-values[i-1].bit_length()
        assert d in (0,1)
        if d and values[i]!=2*values[i-1] and first is None:
            first = (values[i], [phases[q], phases[p]],
                     values[q].bit_length()-values[p].bit_length())
    return first


def reduced_graph(values, parents):
    arcs={v:Counter(values[k] for k in pair)
          for v,pair in zip(values[1:],parents)}
    for v in values[1:-1]:
        out=sum(a.get(v,0) for a in arcs.values())
        if out==1:
            successor=next(w for w,a in arcs.items() if v in a)
            del arcs[successor][v]
            arcs[successor].update(arcs[v])
            del arcs[v]
    return {k:sorted(v.elements()) for k,v in arcs.items()}


def main():
    v1=[1,2,4,5,10,20,25,35]
    v2=[1,2,4,5,10,20,30,35]
    common=[(0,0),(1,1),(0,2),(3,3),(4,4)]
    p1=common+[(3,5),(4,6)]
    p2=common+[(4,5),(3,6)]
    a,b=verify(v1,p1),verify(v2,p2)
    assert a==(35,[2,1],1) and b==(35,[2,1],2)
    graph=reduced_graph(v1,p1)
    assert graph==reduced_graph(v2,p2)
    # Flammenkamp's class 135 at p=9,q=3 (DVI p.102).
    f=[1,2,4,8,16,32,33,49,82,115,230,460,575]
    pf=[(i,i) for i in range(5)]+[(0,5),(4,6),(6,7),(6,8),(9,9),(10,10),(9,11)]
    assert verify(f,pf)==(82,[2,1],0)
    # Flammenkamp's class 143, p=11,q=4.
    v=[1,2,4,8,16,32,64,96,97,194,388,776,873,1746,2619]
    pv=[(i,i) for i in range(6)]+[(5,6),(0,7),(8,8),(9,9),(10,10),(8,11),(12,12),(12,13)]
    assert verify(v,pv)==(2619,[3,3],1)
    u=[1,2,4,8,12,13,26,52,104,208,416,429,637]
    pu=[(i,i) for i in range(3)]+[(2,3),(0,4)]+[(i,i) for i in range(5,10)]+[(5,10),(9,11)]
    assert verify(u,pu)==(637,[3,2],1) and u[-1].bit_count()==7
    assert 575*1025==589375 and 589375*((1<<20)+1)==618005069375
    print(json.dumps({"same_reduced_graph":graph,"different_gaps":[a,b],
          "first_rises_in_historical_examples":[verify(f,pf),verify(v,pv),verify(u,pu)]},sort_keys=True))


if __name__=="__main__":
    main()
