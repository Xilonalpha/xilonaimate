"""Reproduce the low-phase spectrum and verify its labelled examples."""
from itertools import combinations_with_replacement
import json
from replay import replay_chain

SPECTRUM={(1,0):{1},(1,1):set(),(2,1):{0,1,2},(2,2):{1,2}}


def check(a,p,t,j,g):
    r=replay_chain(a,p)
    assert r["f"]==t+1 and r["deficit"]==1 and r["s"]==t
    assert a[-1].bit_length()==a[-2].bit_length()+1
    x,y=sorted(p[-1],reverse=True)
    ph=[i+1-v.bit_length() for i,v in enumerate(a)]
    assert [ph[x],ph[y]]==[t,j]
    assert a[x].bit_length()-a[y].bit_length()==g
    return dict(t=t,R_phase=j,g=g,A=a[x],R=a[y],B=a[-1],chain=a,parents=p)


def small_grid(nmax=90,depth=10):
    rows={}
    def dfs(a,phase):
        if len(a)==depth+1:
            return
        for p,q in combinations_with_replacement(range(len(a)),2):
            z=a[p]+a[q]
            if not a[-1]<z<=nmax:
                continue
            if z.bit_length()==a[-1].bit_length():
                if phase[-1]<2: dfs(a+[z],phase+[phase[-1]+1])
            elif z==2*a[-1]:
                dfs(a+[z],phase+[phase[-1]])
            else:
                t,j=phase[q],phase[p]
                if (t,j) not in SPECTRUM or t!=phase[-1]:
                    continue
                if z.bit_count()==(1<<t)-1:
                    g=a[q].bit_length()-a[p].bit_length()
                    assert g in SPECTRUM[t,j], (a,z,t,j,g)
                    rows[t,j,g]=rows.get((t,j,g),0)+1
    dfs([1],[0])
    assert set(rows)=={(t,j,g) for (t,j),gs in SPECTRUM.items() for g in gs}
    return [list(k)+[v] for k,v in sorted(rows.items())]


def main():
    rows=[
        ([1,2,3,4],[[0,0],[0,1],[0,2]],1,0,1),
        ([1,2,4,5,10,15,25],[[0,0],[1,1],[0,2],[3,3],[3,4],[4,5]],2,1,0),
        ([1,2,3,6,12,15,21],[[0,0],[0,1],[2,2],[3,3],[2,4],[3,5]],2,1,1),
        ([1,2,4,5,10,20,30,35],[[0,0],[1,1],[0,2],[3,3],[4,4],[4,5],[3,6]],2,1,2),
        ([1,2,3,6,12,24,27,54,81],[[0,0],[0,1],[2,2],[3,3],[4,4],[2,5],[6,6],[6,7]],2,2,1),
        ([1,2,4,5,7,14,28,35],[[0,0],[1,1],[0,2],[1,3],[4,4],[5,5],[4,6]],2,2,2),
    ]
    witnesses=[check(*row) for row in rows]
    print(json.dumps(dict(bounded_counts=small_grid(),nmax=90,depth=10,
                          witnesses=witnesses),sort_keys=True,indent=2))


if __name__=="__main__":
    main()
