"""Graft complementary-phase leaves only into proved inherited cells."""
import argparse,json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from collections import Counter
import ratio_screen as producer
from ratio_screen import models
from phase_wave import check_head,need
import ratio_kernel
from phase_portfolio import scope
from xilon_checkpoint_core import graft

def one(p):
    old=json.loads(p.read_bytes());i=old['id']
    g,j=producer.model_register()[i];n=len(g)
    D=models(g,j);check_head.HEAD_PREFIX_LIMIT=80
    found=Counter();P=producer.conditions(g,j)
    for r in old['grafts']:
        # Untrusted bound traces are used only to propose candidate leaves.
        # The public verifier derives the boxes again and checks each cut.
        todo=[(r['box'][0],r['box'][1],r['proof'],())]
        while todo:
            lo,hi,node,path=todo.pop();lo=list(lo);hi=list(hi)
            for upper,u,v,_,_ in node[0]:(hi if upper else lo)[u]=v
            op=node[1]
            if op=='pending':
                for t,(a,b) in enumerate(P):
                    k=producer.classify(a,b,D,lo,hi)
                    if k is not None:
                        need(ratio_kernel.leaf(g,j,D,lo,hi,['phase-pair',t,k]),'independent ratio replay rejected candidate')
                        graft(r['proof'],path,[[],['phase-pair',t,k]])
                        found[(t,k)]+=1;break
            elif isinstance(op,list) and op[0]=='split':
                _,u,v,A,B=op
                h=hi[:];h[u]=v;l=lo[:];l[u]=v+1
                todo.extend(((lo,h,A,path+(0,)),(l,hi,B,path+(1,))))
    if found:
        d=sum(found.values())
        need(d<=old['pending'],'too many candidate leaves')
        old['pending']-=d;old['status']='partial' if old['pending'] else 'closed'
        old['node_types']['pending']-=d
        if not old['node_types']['pending']:del old['node_types']['pending']
        old['node_types']['phase-pair']=old['node_types'].get('phase-pair',0)+d
        dst=p.with_suffix('.alt');tmp=dst.with_suffix('.alt.tmp')
        tmp.write_text(json.dumps(old,separators=(',',':'))+'\n');tmp.replace(dst)
        return p.stem,old['pending'],dict((str(k),v) for k,v in found.items())
    return p.stem,old['pending'],{}

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('work',type=Path);q=a.parse_args()
    S=scope();producer.model_register()
    # Only use a complete producer output, and favor an already resumed tree.
    paths=[]
    for p in sorted(q.work.glob('*.out')):
        r=p.with_suffix('.retry')
        if r.exists():p=r
        i=json.loads(p.read_bytes())
        if i['id'] in S and i['pending']:paths.append(p)
    with ProcessPoolExecutor(max_workers=4) as ex:
        for x in ex.map(one,paths):print(json.dumps(x),flush=True)
