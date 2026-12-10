"""Deduplicate candidates by canonical ID, selecting the smaller complete tree."""
import argparse
from collections import Counter
import json
import lzma
from pathlib import Path
from priority import scope,need

def freeze(out,raw):
    out.mkdir(exist_ok=True)
    S=list(sorted(scope().items()))
    candidates={};by={};encountered={}
    for path in raw:
        with path.open('rb') as src:
            while True:
                offset=src.tell()
                l=src.readline()
                if not l:break
                r=json.loads(l)
                i=r['rank'];need(type(i) is int and 0<=i<len(S),'bad rank')
                ident,(g,j)=S[i]
                profile=r['profile']
                need(profile in ('colored','terminal-symmetry') and r['multiplicity']==1 and tuple(map(tuple,r['head']))==g and r['first']==j,
                     'bad candidate domain')
                need(i not in encountered.setdefault(profile,set()),'duplicate candidate in profile')
                encountered[profile].add(i)
                by.setdefault(profile,Counter())[r['status']]+=1
                if r['status']!='closed':continue
                if i not in candidates or r['nodes']<candidates[i][0]:
                    candidates[i]=(r['nodes'],profile,path,offset)
    for p,who in encountered.items():need(len(who)==len(S),'incomplete schedule')
    for s in range(8):
        with lzma.open(out/f'pack-{s:02}.xz','wt',preset=4) as z:
            for i,(_,_,path,offset) in sorted(candidates.items()):
                if i%8!=s:continue
                with path.open('rb') as src:
                    src.seek(offset);r=json.loads(src.readline())
                r['id']=S[i][0]
                z.write(json.dumps(r,separators=(',',':'))+'\n')
    return dict(by_producer=by,candidate_unique=len(candidates),
                chosen_profiles=Counter(profile for _,profile,_,_ in candidates.values()))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('out',type=Path);p.add_argument('raw',nargs='+',type=Path)
    a=p.parse_args()
    print(json.dumps(freeze(a.out,a.raw),indent=2,sort_keys=True))
