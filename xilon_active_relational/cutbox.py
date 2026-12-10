"""Put an exact finite band on the most significant remaining gap first."""
import argparse,json,subprocess
from pathlib import Path
import round17
from round20 import prepare
from propose import front
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from xilon_checkpoint_core import graft

def run(parent,binary,nodes,step,axis):
    p=prepare(parent);g,j=model_register()[p['id']]
    D=models(g,j);n=len(g);query=head_line(g,j,n,D).rstrip()
    new=0
    with subprocess.Popen([str(binary.resolve()),str(nodes),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def make(lo,hi):
            proc.stdin.write(query+' '+flat_box(lo,hi)+'\n');proc.stdin.flush()
            return json.loads(proc.stdout.readline())['proof']
        def go(lo,hi,i,cut):
            if hi[i] is not None and hi[i]<=cut:return make(lo,hi)
            if cut<=lo[i]:return make(lo,hi)
            l=lo[:];h=hi[:];l[i]=cut+1;h[i]=cut
            R=make(l,hi) if hi[i] is None else go(l,hi,i,cut+step)
            L=make(lo,h)
            return [[],['split',i,cut,L,R]]
        for r in p['grafts']:
            for key,lo,hi in list(front(r)):
                i=axis if axis>=0 else next((u for u in range(n-1,-1,-1) if hi[u]!=lo[u]),n-1)
                P=go(lo,hi,i,lo[i]+step-1)
                graft(r['proof'],key,P)
                new+=sum(1 for _ in front(dict(box=(lo,hi),proof=P)))
        proc.stdin.close()
        if proc.wait():raise ValueError('bad producer exit')
    p['pending']=new
    print(json.dumps(p,separators=(',',':')))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('binary',type=Path)
    a.add_argument('--nodes',type=int,default=95000);a.add_argument('--step',type=int,default=6)
    a.add_argument('--axis',type=int,default=-1)
    q=a.parse_args();run(q.parent,q.binary,q.nodes,q.step,q.axis)
