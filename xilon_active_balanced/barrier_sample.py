"""Preserve only refinements that actually use the proved dyadic barrier."""
import argparse,json,lzma
from pathlib import Path
from round20 import scope
from mosaic import digest,need,recover,tree_counts

def relevant(p):
    stack=[p];n=0
    while stack:
        leaf=stack.pop()[1]
        if isinstance(leaf,list) and leaf[0]=='split':stack.extend(leaf[3:5])
        elif isinstance(leaf,list) and leaf[0]=='dyadic-barrier':n+=1
    return n

def make(work,out,select):
    R=scope();n=0
    with lzma.open(out,'wt',preset=6) as z:
        for f in sorted(work.glob('*.barrier')):
            if select and f.stem not in select:continue
            q=json.loads(f.read_bytes())
            if q['id'] not in R:continue
            old=f.with_suffix('.parent').read_bytes();p=json.loads(old)
            a=recover(p,q,digest(old));g=[];P=p['pending']
            for root,cells in a['grafts']:
                keep=[]
                for k,sub in cells:
                    hits=relevant(sub)
                    if not hits:continue
                    P+=tree_counts(sub)[0]-1;n+=hits
                    keep.append([k,sub])
                if keep:g.append([root,keep])
            if not g:continue
            need(P>0,'complete case not allowed in partial sample')
            z.write(json.dumps(dict(a,grafts=g,reported=P),separators=(',',':'))+'\n')
    need(n,'no dyadic barriers')
    print(n)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--select',action='append',default=[])
    q=a.parse_args();make(q.work,q.out,q.select)
