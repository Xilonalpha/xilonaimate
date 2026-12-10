"""Propose only substitutions in inherited pending cells; replay is mandatory."""
import argparse,json,subprocess
from pathlib import Path
from mosaic import ROOT
from core_wave import models,head_line,flat_box
from ratio_screen import model_register
from xilon_checkpoint_core import graft

def front(r):
    todo=[(*r['box'],r['proof'],())]
    while todo:
        lo,hi,p,k=todo.pop();lo=list(lo);hi=list(hi)
        for z,i,x,_,_ in p[0]:(hi if z else lo)[i]=x
        if p[1]=='pending':yield k,lo,hi
        elif isinstance(p[1],list) and p[1][0]=='split':
            _,i,x,u,v=p[1];l=lo[:];h=hi[:];l[i]=x+1;h[i]=x
            todo.extend(((lo,h,u,k+(0,)),(l,hi,v,k+(1,))))

def run(src,binary,nodes,mode):
    q=json.loads(src.read_bytes());g,j=model_register()[q['id']];D=models(g,j)
    line=head_line(g,j,len(g),D).rstrip()
    new=0
    with subprocess.Popen([str(binary.resolve()),str(nodes),'0',mode],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        for r in q['grafts']:
            for k,lo,hi in list(front(r)):
                if sum(lo)>1200:new+=1;continue
                p.stdin.write(line+' '+flat_box(lo,hi)+'\n');p.stdin.flush()
                proposal=json.loads(p.stdout.readline())
                graft(r['proof'],k,proposal['proof'])
                new+=sum(1 for _ in front(dict(box=(lo,hi),proof=proposal['proof'])))
        p.stdin.close()
        if p.wait()!=0:raise ValueError('bad producer exit')
    q['pending']=new
    print(json.dumps(q,separators=(',',':')))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path);p.add_argument('exe',type=Path)
    p.add_argument('--nodes',type=int,default=9500);p.add_argument('--mode',default='rise-core-phase')
    a=p.parse_args();run(a.source,a.exe,a.nodes,a.mode)
