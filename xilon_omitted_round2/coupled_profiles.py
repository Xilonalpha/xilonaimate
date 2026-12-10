"""Intersect independent upper bounds for each identical run profile."""
import argparse,hashlib,json
from pathlib import Path
from collections import Counter
import shape_runs,first_run
def replay(alt):
    A={};B={}
    shape_runs.run(19,alt,A.__setitem__)
    first_run.compute(alt,11,14,B.__setitem__)
    if A.keys()!=B.keys():raise ValueError('incompatible physical scopes')
    X={};H={}
    for p,a in sorted(A.items(),key=lambda z:(sum(z[0]),z[0])):
        b=B[p];f=sum(p);v=min(a,b)
        X.setdefault(f,Counter())[0 if not v else 1 if v<513 else 2]+=1
        H.setdefault(f,hashlib.sha256()).update((json.dumps([p,v],separators=(',',':'))+'\n').encode())
    names=('impossible','bounded','open')
    return dict(schema='xilon.retained-run-profiles.coupled.v1',
                per_f=[dict(f=f,**{x:c[i] for i,x in enumerate(names)}) for f,c in sorted(X.items())],
                totals={x:sum(c[i] for c in X.values()) for i,x in enumerate(names)},
                profiles_sha256={str(f):h.hexdigest() for f,h in H.items()},
                max_open_f_for_shortest=max(f for f,c in X.items() if f<29 and c[2]))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--check',type=Path);o=a.parse_args()
    r=replay(bool(o.check))
    if o.check and json.loads(o.check.read_bytes())!=r:raise ValueError('independent exact replay differs')
    print(json.dumps(r,indent=2,sort_keys=True))
