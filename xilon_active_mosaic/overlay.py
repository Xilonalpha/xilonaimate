"""Restrict alternate valid geometric partitions to a remaining exact box."""
import argparse,json
from pathlib import Path
from mosaic import fuse,SUFFIXES,tree_counts,need
from propose import front
from xilon_checkpoint_core import graft
from ratio_screen import model_register
from core_wave import models,check_head
import phase_wave,ratio_kernel

def restrict(proof,box):
    lo,hi=(list(x) for x in box);trace=[]
    while True:
        cuts,leaf=proof
        for high,i,z,typ,t in cuts:
            if high:
                if hi[i] is not None and hi[i]<=z:continue
                hi[i]=z
            else:
                if lo[i]>=z:continue
                lo[i]=z
            trace.append([high,i,z,typ,t])
            if hi[i] is not None and hi[i]<lo[i]:return [trace,'empty']
        if not (isinstance(leaf,list) and leaf[0]=='split'):return [trace,leaf]
        _,i,v,A,B=leaf
        if lo[i]>v:proof=B;continue
        if hi[i] is not None and hi[i]<=v:proof=A;continue
        h=hi[:];h[i]=v;l=lo[:];l[i]=v+1
        return [trace,['split',i,v,restrict(A,(lo,h)),restrict(B,(l,hi))]]

def try_overlay(parent):
    raw=parent.read_bytes();p=json.loads(raw)
    variants=[]
    for suffix in SUFFIXES:
        f=parent.with_suffix('.'+suffix)
        if f.exists():variants.append(f.read_bytes())
    E,_,_=fuse(raw,variants)
    candidates=[json.loads(s) for s in variants]
    S={}
    for q in candidates:
        for r in q['grafts']:S.setdefault(tuple(r['path']),[]).append(r['proof'])
    G={tuple(r['path']):r for r in p['grafts']}
    for path,items in E['grafts']:
        r=G[tuple(path)]
        for cell,sub in items:graft(r['proof'],cell,sub)
    g,j=model_register()[p['id']];D=models(g,j);check_head.HEAD_PREFIX_LIMIT=80
    ratio_kernel.activate();hits=0
    for root,r in G.items():
        for path,lo,hi in list(front(r)):
            for tree in S.get(root,()):
                try:
                    sub=restrict(tree,(lo,hi))
                    if tree_counts(sub)[0]!=0:continue
                    V=phase_wave.check(g,j,len(g),sub,raw=D,initial_box=(lo,hi),threshold=512)
                    need(V,'empty overlay proof')
                except (ValueError,RecursionError):continue
                graft(r['proof'],path,sub);hits+=1;break
    p['pending']=E['reported']-hits
    print(parent.stem,hits,p['pending'],flush=True)
    if hits:
        dst=parent.with_suffix('.overlay');tmp=dst.with_suffix('.overlay.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(dst)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);z=a.parse_args()
    try_overlay(z.parent)
