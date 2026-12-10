"""Pack only a small sample of subtrees using the new checked ratio guard."""
import argparse,json,lzma
from pathlib import Path
from phase_portfolio import scope
from phase_wave import recover,digest,need

def stats(p):
    stack=[p];counts=[0,0]
    while stack:
        leaf=stack.pop()[1]
        if leaf=='pending':counts[0]+=1
        elif isinstance(leaf,list) and leaf[0]=='split':stack.extend(leaf[3:5])
        elif isinstance(leaf,list) and leaf[0]=='phase-pair':counts[1]+=1
    return counts

def collect(work,out):
    R=scope();choices=[]
    for f in work.glob('*.alt'):
        q=json.loads(f.read_bytes())
        if q['id'] not in R:continue
        z=f.with_suffix('.parent').read_bytes();p=json.loads(z)
        a=recover(p,q,digest(z));g=[]
        for path,items in a['grafts']:
            for cell,sub in items:
                pending,hits=stats(sub)
                if hits:g.append((len(json.dumps(sub)),path,cell,sub,pending,hits))
        if g:
            # There is no graph credit here: these are individual verified
            # refinements from a case that still has other unresolved cells.
            g.sort(key=lambda t:(t[0],t[1],t[2]))
            selected=[];report=p['pending']
            for _,path,cell,sub,pending,hits in g[:3]:
                selected.append((path,cell,sub));report+=pending-1
            if report>0:
                by={}
                for path,cell,sub in selected:by.setdefault(tuple(path),[]).append([cell,sub])
                a['grafts']=list(by.items());a['reported']=report
                choices.append((len(json.dumps(a)),a['id'],a))
    need(choices,'no phase-pair witness')
    with lzma.open(out,'wt',preset=6) as f:
        f.write(json.dumps(sorted(choices)[0][2],separators=(',',':'))+'\n')

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);a.add_argument('out',type=Path)
    p=a.parse_args();collect(p.work,p.out)
