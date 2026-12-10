"""Preserve checked equality subcases without closing their parent cells."""
import argparse,json,subprocess
from pathlib import Path
from round17 import scope
from round20 import prepare
from propose import front
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from relation_kernel import cases
from screen import candidates
def run(parent,binary,nodes):
    p=prepare(parent)
    g,j=model_register()[p['id']]
    D=models(g,j);n=len(g);hits=0
    with subprocess.Popen([str(binary.resolve()),str(nodes),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def make(rows,lo,hi):
            line=head_line(g,j,n,[*D,*rows]).rstrip()
            proc.stdin.write(line+' '+flat_box(lo,hi)+'\n');proc.stdin.flush()
            return json.loads(proc.stdout.readline())
        for r in p['grafts']:
            if hits>=2:break
            for key,lo,hi in list(front(r)):
                if hits>=2:break
                for t in candidates(g,D,lo,hi,'collision')[:8]:
                    z=make(cases(n,*t)[1],lo,hi)
                    if z['status']=='closed':
                        graft(r['proof'],key,[[],['rel-open',*t,[None,z['proof'],None]]])
                        hits+=1;break
        proc.stdin.close()
        if proc.wait():raise ValueError('bad producer exit')
    print(parent.stem,hits,p['pending'],flush=True)
    if hits:
        dst=parent.with_suffix('.partialrel');tmp=dst.with_suffix('.partialrel.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(dst)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('binary',type=Path)
    a.add_argument('--nodes',type=int,default=22000)
    q=a.parse_args();run(q.parent,q.binary,q.nodes)
