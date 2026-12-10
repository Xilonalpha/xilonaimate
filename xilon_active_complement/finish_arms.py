"""Resume only the missing arms of a separately verified relative equality."""
import argparse,json,subprocess
from contextlib import ExitStack
from pathlib import Path
from round14 import ROOT,scope
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from relation_kernel import cases

def frontier(p,box):
    stack=[(p,box[0],box[1])]
    while stack:
        node,lo,hi=stack.pop()
        lo=list(lo);hi=list(hi)
        for high,i,z,_,_ in node[0]:(hi if high else lo)[i]=z
        op=node[1]
        if isinstance(op,list) and op[0]=='rel-open':yield node,lo,hi
        elif isinstance(op,list) and op[0]=='split':
            _,i,z,A,B=op;h=hi[:];h[i]=z;l=lo[:];l[i]=z+1
            stack.extend(((A,lo,h),(B,l,hi)))

def run(path,budget,ladder):
    p=json.loads(path.read_bytes());g,j=model_register()[p['id']]
    if p['id'] not in scope():return
    D=models(g,j);n=len(g);arms=full=0
    relative=ROOT/'xilon_active_relational'/'work'
    stable=ROOT/'xilon_active_balanced'/'work'
    binaries=(stable/'pair',relative/'axis',stable/'geom',stable/'barrier')
    with ExitStack() as stack:
        engines=[stack.enter_context(subprocess.Popen([str(e),str(budget),'0','rise-core-phase'],
                      stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)) for e in binaries]
        for r in p['grafts']:
            for node,lo,hi in frontier(r['proof'],r['box']):
                op=node[1]
                for i,branch in enumerate(op[4]):
                    if branch is not None:continue
                    rows=cases(n,*op[1:4])[i]
                    def solve(R):
                        line=head_line(g,j,n,[*D,*R]).rstrip()+' '+flat_box(lo,hi)+'\n'
                        for proc in engines:
                            proc.stdin.write(line);proc.stdin.flush()
                            q=json.loads(proc.stdout.readline())
                            if q['status']=='closed':return q['proof']
                        return None
                    if not ladder:
                        child=solve(rows)
                    else:
                        u,v,d=op[1:4];direction=-1 if i==0 else 1
                        far=0 if i==0 else 2
                        def cover(parent,level):
                            if level>ladder:return solve(parent)
                            pivot=d+direction*level
                            sub=[None]*3
                            for s in (1,2-far):
                                new=[*parent,*cases(n,u,v,pivot)[s]]
                                sub[s]=solve(new)
                                if sub[s] is None:return None
                            sub[far]=cover([*parent,*cases(n,u,v,pivot)[far]],level+1)
                            if sub[far] is None:return None
                            return [[],['rel-cover',u,v,pivot,sub]]
                        child=cover(list(rows),1)
                    if child is not None:
                        op[4][i]=child;arms+=1
                if all(t is not None for t in op[4]):op[0]='rel-cover';full+=1
        for proc in engines:
            proc.stdin.close()
            if proc.wait():raise ValueError('bad producer exit')
    p['pending']-=full
    complete=not any(list(frontier(r['proof'],r['box'])) for r in p['grafts'])
    suffix=('ladder' if ladder else 'rfinish') if complete else ('pendingladder' if ladder else 'pendingarms')
    if arms:
        dst=path.with_suffix('.'+suffix);tmp=dst.with_suffix('.'+suffix+'.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(dst)
    print(path.stem,arms,full,p['pending'],suffix,flush=True)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('path',type=Path);a.add_argument('--nodes',type=int,default=95000)
    a.add_argument('--ladder',type=int,choices=(0,1,2),default=0)
    q=a.parse_args();run(q.path,q.nodes,q.ladder)
