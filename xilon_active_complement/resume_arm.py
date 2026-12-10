"""Refine unfinished child proofs without losing their certified siblings."""
import argparse,json,subprocess
from contextlib import ExitStack
from pathlib import Path
from round14 import ROOT,scope,mosaic
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from relation_kernel import cases
from xilon_checkpoint_core import graft
from finish_arms import frontier
from propose import front

def children(path,budget,rounds):
    p=json.loads(path.read_bytes());g,j=model_register()[p['id']]
    if p['id'] not in scope():return
    D=models(g,j);n=len(g);arms=full=0
    stable=ROOT/'xilon_active_balanced'/'work';relative=ROOT/'xilon_active_relational'/'work'
    binaries=(stable/'pair',relative/'axis',stable/'reverse')
    with ExitStack() as stack:
        engines=[stack.enter_context(subprocess.Popen([str(e),str(budget),'0','rise-core-phase'],
                      stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)) for e in binaries]
        for r in p['grafts']:
            for node,lo,hi in frontier(r['proof'],r['box']):
                op=node[1]
                for i,branch in enumerate(op[4]):
                    if branch is not None:continue
                    rows=cases(n,*op[1:4])[i];line=head_line(g,j,n,[*D,*rows]).rstrip()
                    def run(proc,L,H):
                        proc.stdin.write(line+' '+flat_box(L,H)+'\n');proc.stdin.flush()
                        return json.loads(proc.stdout.readline())['proof']
                    def count(p):return mosaic.tree_counts(p)[0]
                    proposals=[run(e,lo,hi) for e in engines]
                    P=proposals[0]
                    for s in proposals[1:]:P=mosaic.join(P,s)
                    for w in range(rounds):
                        open_cells=list(front(dict(box=(lo,hi),proof=P)))
                        if not open_cells or len(open_cells)>48:break
                        for path1,L,H in open_cells:
                            new=run(engines[w%len(engines)],L,H)
                            if count(new)<2:graft(P,path1,new)
                    if count(P)==0:
                        op[4][i]=P;arms+=1
                if all(t is not None for t in op[4]):op[0]='rel-cover';full+=1
        for proc in engines:
            proc.stdin.close()
            if proc.wait():raise ValueError('bad producer exit')
    p['pending']-=full
    complete=not any(list(frontier(r['proof'],r['box'])) for r in p['grafts'])
    if arms:
        suffix='resumearm' if complete else 'pendingresume'
        dst=path.with_suffix('.'+suffix);tmp=dst.with_suffix('.'+suffix+'.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(dst)
    print(path.stem,arms,full,p['pending'],complete,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('path',type=Path)
    a.add_argument('--nodes',type=int,default=38000);a.add_argument('--rounds',type=int,default=3)
    q=a.parse_args();children(q.path,q.nodes,q.rounds)
