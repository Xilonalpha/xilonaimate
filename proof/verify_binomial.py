"""Independent Fraction-based checker; reads the certificate but not the generator."""
from fractions import Fraction
from math import prod
from collections import Counter
import json
from pathlib import Path
d=json.loads(Path('binomial_certificate.json').read_text())
assert d['small_steps']==9
assert sorted(map(int,d['finite']))==list(range(9,22))
assert Fraction(3,2)**22 < 2**(22-9) and Fraction(3,2)<2
def verify_table(table,S):
    assert sorted(map(int,table))==list(range(S,22))
    out={}
    for key,rows in table.items():
        m=int(key); dlt=m-S
        trie={tuple(r['prefix']):r for r in rows}
        assert len(trie)==len(rows)
        examined=set();count=Counter()
        def check(prefix):
            assert prefix not in examined
            examined.add(prefix)
            r=trie[prefix];k=len(prefix)
            assert k<=m and all(t>=1 for t in prefix) and tuple(sorted(prefix))==prefix
            F=tuple((2**t)+1 for t in prefix)
            exact=prod(F)
            assert r['weight']==exact.bit_count()
            normalized=Fraction(exact,2**sum(prefix))
            kind=r['kind'];count[kind]+=1
            if kind=='weight':
                assert exact.bit_count()*2**(m-k)<=2**S
            elif kind=='upper_level':
                assert normalized>=2**(dlt+1)
            elif kind=='branch':
                t0=prefix[-1] if prefix else 1
                end=r['cutoff']
                assert k<m and end>=t0
                assert normalized*(1+Fraction(1,2**end))**(m-k) < 2**dlt
                for t in range(t0,end):check(prefix+(t,))
            else:raise ValueError(r)
        check(())
        assert examined==set(trie)
        out[m]=dict(nodes=len(examined),types=dict(count))
    return out
out=verify_table(d["finite"],9)
smaller={s:sum(r["nodes"] for r in verify_table(d["smaller"][str(s)],s).values()) for s in range(9)}
vals=[int(v,16) for v in d['positive_control']['values']]
ops=d['positive_control']['parents']
assert vals[0]==1 and len(vals)==len(ops)+1
small=[];edges=[];big=[];b=[0]
for i,(j,k) in enumerate(ops,1):
    assert 0<=k<=j<i and vals[i]==vals[j]+vals[k]>vals[i-1]
    delta=vals[i].bit_length()-vals[i-1].bit_length()
    assert delta in (0,1)
    if delta==0:small.append(i)
    if j==k==i-1:
        b.append(b[-1]);continue
    edges.append([b[j],b[k]]);b.append(len(edges))
    if delta:big.append(len(edges))
assert len(small)==9 and len(ops)==524 and vals[-1]==9*(2**512-1) and vals[-1].bit_count()==512
assert edges==[[i,i] for i in range(11)] and big==[10,11]
assert vals[-1].bit_length()-1==515
answer=dict(summary=out,smaller_case_nodes=smaller,total_nodes=sum(z['nodes'] for z in out.values()),m11_nodes=out[11]['nodes'],control=dict(length=len(ops),small=len(small),weight=vals[-1].bit_count(),level=vals[-1].bit_length()-1,edges=edges,big=big,graph_index=30639))
Path('binomial_verification.json').write_text(json.dumps(answer,indent=2)+'\n')
print(answer)
