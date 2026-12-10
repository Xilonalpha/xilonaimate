import json,collections
from pathlib import Path
src=Path('/mnt/data/xilon645.json'); data=json.loads(src.read_text()); out=[]
for row in data['rows']:
    factors=[set()]
    for i,(j,k) in enumerate(row['edges'],1):
        f=factors[j]&factors[k]
        if j==k: f=f|{i}
        factors.append(f)
    ids=sorted(factors[-1]); r=len(ids); W=row['weight']
    assert W%(2**r)==0
    out.append(dict(row,common_factor_nodes=ids,common_factor_count=r,residual_weight=W//2**r,extra_factors=r-row['terminal_factors']))
result={'total':len(out),'with_extra_factors':sum(x['extra_factors']>0 for x in out),'with_factors':sum(x['common_factor_count']>0 for x in out),'factor_counts':dict(collections.Counter(x['common_factor_count'] for x in out)),'mixed_final_with_factors':sum(x['terminal_factors']==0 and x['common_factor_count']>0 for x in out),'rows':out}
print({k:v for k,v in result.items() if k!='rows'})
Path('/mnt/data/xilon646.json').write_text(json.dumps(result,indent=2))
