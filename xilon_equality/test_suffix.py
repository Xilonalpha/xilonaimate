"""Small bounded differential tests; not used in the proof."""
import json
from itertools import combinations_with_replacement
from suffix import certify


def bounded_checks(limit=24, depth=7):
    buckets = {}
    repair = None
    def visit(a, parents, cuts):
        nonlocal repair
        if cuts:
            got = certify(a,parents)
            K=(len(cuts),got["D"],len(got["gaps"]))
            buckets[K]=buckets.get(K,0)+1
            if (repair is None and got["D"] <= 1 and len(cuts)==1 and
                got["anchor"]>cuts[0] and
                (1<<(cuts[0]-(a[cuts[0]].bit_length()-1)))>a[cuts[0]].bit_count()):
                repair = dict(values=a,parents=parents,result=got)
        if len(a)==depth+1:
            return
        i = len(a)
        for p,q in combinations_with_replacement(range(i),2):
            z=a[p]+a[q]
            if not a[-1] < z <= limit:
                continue
            small = z.bit_length()==a[-1].bit_length()
            cut = not small and z!=2*a[-1]
            visit(a+[z],parents+[[p,q]],cuts+[i] if cut else cuts)
    visit([1],[],[])
    return dict(by_cut_deficit_tail=[[*k,v] for k,v in sorted(buckets.items())],
                checked=sum(buckets.values()),cut_not_saturated=repair,
                limit=limit,depth=depth)


def lifted(gaps):
    a=[1,2,4,8,12,13,26,39]
    P=[[0,0],[1,1],[2,2],[2,3],[0,4],[5,5],[5,6]]
    for g in gaps:
        k=len(a)-1
        for _ in range(g):
            i=len(a)-1
            P.append([i,i]); a.append(a[-1]*2)
        P.append([k,len(a)-1]); a.append(a[k]+a[-1])
    return certify(a,P)


if __name__=="__main__":
    report=bounded_checks()
    examples = []
    for i in range(5):
        clean=[16<<j for j in range(i)]
        collide=clean+[sum(clean)+3]
        x=lifted(clean); y=lifted(collide)
        assert x["D"]==0 and y["D"]==1
        if i:
            assert y["repeated_positions"]==[(sum(clean)+5,2)]
        examples.append([x,y])
    report["anchor_39_examples"]=examples
    print(json.dumps(report,indent=2,sort_keys=True))
