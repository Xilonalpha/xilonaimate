"""Pack only relative refinements whose containing graph remains open."""
import argparse,json,lzma
from pathlib import Path
from round17 import scope
from mosaic import digest,need,recover

def stats(p):
    stack=[p];pending=tags=0
    while stack:
        leaf=stack.pop()[1]
        if leaf=='pending':pending+=1
        elif isinstance(leaf,list) and leaf[0]=='split':stack.extend(leaf[3:5])
        elif isinstance(leaf,list) and leaf[0] in ('rel-cover','rel-open'):
            tags+=1
            if leaf[0]=='rel-open':pending+=1
    return pending,tags

def make(work,out,kind):
    R=scope();n=0
    with lzma.open(out,'wt',preset=6) as z:
        for f in sorted(work.glob('*.'+kind)):
            q=json.loads(f.read_bytes())
            if q['id'] not in R or not q['pending']:continue
            old=f.with_suffix('.parent').read_bytes();p=json.loads(old)
            a=recover(p,q,digest(old));g=[];P=p['pending']
            for root,cells in a['grafts']:
                keep=[]
                for k,sub in cells:
                    pending,tags=stats(sub)
                    if not tags:continue
                    P+=pending-1;n+=tags
                    keep.append([k,sub])
                if keep:g.append([root,keep])
            if not g:continue
            need(P>0,'complete case not allowed in partial sample')
            z.write(json.dumps(dict(a,grafts=g,reported=P),separators=(',',':'))+'\n')
    need(n,'no relational branch')
    print(n)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--kind',choices=('rel','collision','partialrel'),default='rel')
    q=a.parse_args();make(q.work,q.out,q.kind)
