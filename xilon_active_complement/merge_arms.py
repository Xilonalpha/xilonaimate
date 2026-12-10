"""Merge complementary child certificates inside the same relative partition."""
import argparse,json
from pathlib import Path
from round14 import scope
from mosaic import need,tree_counts

def merge(old,variants):
    if not variants:return 0
    trace,leaf=old
    for z in variants:need(z[0]==trace,'changed enclosing propagation')
    if isinstance(leaf,list) and leaf[0]=='rel-open':
        for q in variants:
            new=q[1]
            need(isinstance(new,list) and new[0] in ('rel-open','rel-cover')
                 and new[1:4]==leaf[1:4] and len(new[4])==3,'changed relative partition')
        for i,z in enumerate(leaf[4]):
            ys=[q[1][4][i] for q in variants if q[1][4][i] is not None]
            if z is not None:need(all(y==z for y in ys),'changed prior child')
            elif ys:leaf[4][i]=min(ys,key=lambda p:tree_counts(p)[1])
        if all(z is not None for z in leaf[4]):
            leaf[0]='rel-cover';return 1
        return 0
    if isinstance(leaf,list) and leaf[0]=='split':
        need(all(isinstance(q[1],list) and q[1][:3]==leaf[:3] for q in variants),'changed enclosing split')
        return sum(merge(leaf[3+i],[q[1][3+i] for q in variants]) for i in (0,1))
    need(all(q[1]==leaf for q in variants),'changed earlier certified leaf')
    return 0

def run(root):
    p=json.loads(root.read_bytes())
    if p['id'] not in scope():return
    F=[]
    for s in ('pendingarms','pendingladder','rfinish','ladder','resumearm','pendingresume'):
        f=root.with_suffix('.'+s)
        if f.exists():F.append(json.loads(f.read_bytes()))
    if not F:return
    opts=[]
    for x in F:
        need(p['id']==x['id'] and p['base_record']==x['base_record'],'changed source')
        opts.append({tuple(g['path']):g for g in x['grafts']})
    n=0
    for r in p['grafts']:
        k=tuple(r['path']);A=[q[k] for q in opts]
        need(all(x['box']==r['box'] for x in A),'changed source box')
        n+=merge(r['proof'],[q['proof'] for q in A])
    p['pending']-=n
    if n:
        from finish_arms import frontier
        complete=not any(list(frontier(r['proof'],r['box'])) for r in p['grafts'])
        s='armmerge' if complete else 'pendingmerge'
        dest=root.with_suffix('.'+s);tmp=dest.with_suffix('.'+s+'.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(dest)
        print(root.stem,n,p['pending'],s)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);z=a.parse_args()
    for p in sorted(z.work.glob('*.partialrel')):run(p)
