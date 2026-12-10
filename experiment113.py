from itertools import combinations_with_replacement
import json
from pathlib import Path

def compress(es):
    es=sorted(es); L=len(es).bit_length(); out=[0]
    for a,b in zip(es,es[1:]): out.append(out[-1]+min(b-a,L))
    return out

def check(es):
    a=sum(1<<e for e in es); b=sum(1<<e for e in compress(es))
    assert a.bit_count()==b.bit_count()
    assert a.bit_length()-1-max(es)==b.bit_length()-1-max(compress(es))
count=0
for m in range(1,9):
    for es in combinations_with_replacement(range(13),m):
        check(es); count+=1
for gap in (10,11,100,10000):
    check([0]*543+[gap]); count+=1
result={'checks':count,'violations':0,'max_formal_terms_tested':544,'gap_threshold_544':10}
Path(__file__).with_name('results113.json').write_text(json.dumps(result,indent=2))
print(result)
