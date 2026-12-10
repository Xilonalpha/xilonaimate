"""Reproduce the exact age bound and phase-zero checks for the first rise."""
import argparse
from itertools import combinations_with_replacement
import json
from pathlib import Path
from replay import replay_chain, require


def check_first(values, parents):
    replay_chain(values, parents)
    phase = [i+1-v.bit_length() for i,v in enumerate(values)]
    cuts = [i for i in range(1,len(values)) if phase[i]==phase[i-1]
            and values[i]!=2*values[i-1]]
    require(cuts,"need a nondoubling rise")
    i = cuts[0]
    p,q = sorted(parents[i-1],reverse=True)
    t,j = phase[i],phase[q]
    delta = (1<<t)-values[i].bit_count()
    C = values[p].bit_count()+values[q].bit_count()-values[i].bit_count()
    require(C>=values[i].bit_length()-values[q].bit_length(),
            "binary carry gap violated")
    if phase[p]==t and delta>=0:
        require(t-j <= (1<<j)+delta,"old-operand age bound violated")
        if j==0:
            dp=(1<<t)-values[p].bit_count()
            require(delta==dp+values[p].bit_length()-values[q].bit_length(),
                    "single-bit formula violated")
    elif delta in (0,1):
        require(delta==1 and t==1 and p==q and phase[p]==0,
                "unexpected bypass of the current phase")
    return dict(vertex=i,t=t,operand_phases=[phase[p],j],deficit=delta,
                carries=C,age_bound=(1<<j)+delta if phase[p]==t and delta>=0 else None)


def test(limit=48,depth=8):
    n=targets=0
    histogram={}
    def dfs(vals, parents):
        nonlocal n,targets
        if len(vals)==depth+1:
            return
        for p,q in combinations_with_replacement(range(len(vals)),2):
            v=vals[p]+vals[q]
            if not vals[-1]<v<=limit:
                continue
            a,b=(vals+[v],parents+[[p,q]])
            if v.bit_length()==vals[-1].bit_length() or v==2*vals[-1]:
                dfs(a,b)
            else:
                r=check_first(a,b)
                n+=1
                if r["deficit"] in (0,1):
                    targets+=1
                    k=(r["deficit"],r["t"],*r["operand_phases"])
                    histogram[k]=histogram.get(k,0)+1
    dfs([1],[])
    examples=[
        ([1,2,3,5],[[0,0],[0,1],[1,2]]),
        ([1,2,3,4],[[0,0],[0,1],[1,1]]),
        ([1,2,4,5,10,15,19],[[0,0],[1,1],[0,2],[3,3],[3,4],[2,5]]),
    ]
    rows=[dict(values=a,parents=p,certificate=check_first(a,p)) for a,p in examples]
    assert [r["certificate"]["deficit"] for r in rows]==[0,1,1]
    return dict(limit=limit,depth=depth,checked=n,near_equality=targets,
                counts=[[*k,v] for k,v in sorted(histogram.items())],examples=rows)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("certificate",type=Path,nargs="?")
    cli.add_argument("--test",action="store_true")
    args=cli.parse_args()
    if args.test:
        r=test()
    else:
        d=json.loads(args.certificate.read_bytes())
        r=check_first(d["values"],d["parents"])
    print(json.dumps(r,sort_keys=True,indent=2))
