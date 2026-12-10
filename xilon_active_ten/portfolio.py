"""Portfolio of exact complementary partitions on selected frontier axes."""
import argparse,hashlib,json,sys,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P/'xilon_active_complement'))
import round14
from round20 import prepare
from propose import front
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from xilon_checkpoint_core import graft
from sparse_prefix import propose

def search_job(job):
    i,p,g,j,D,r,k,lo,hi,ax,step,engine,node_limit=job
    query=head_line(g,j,len(g),D).rstrip()
    with subprocess.Popen([str(engine),str(node_limit),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def make(L,H):
            x=propose(g,j,L,H)
            if x:return [[],x]
            proc.stdin.write(query+' '+flat_box(L,H)+'\n');proc.stdin.flush()
            return json.loads(proc.stdout.readline())['proof']
        u=lo[ax]+step-1
        if hi[ax] is not None and hi[ax]<=u:T=make(lo,hi)
        else:
            L=lo[:];H=hi[:];L[ax]=u+1;H[ax]=u
            T=[[],['split',ax,u,make(lo,H),make(L,hi)]]
        cnt=round14.mosaic.tree_counts(T)
        proc.stdin.close()
        if proc.wait():raise ValueError('bad engine exit')
    return i,r,k,ax,cnt,T

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('--prefix',action='append',default=[])
    a.add_argument('--nodes',type=int,default=80000)
    a.add_argument('--workers',type=int,default=6)
    a.add_argument('--step',type=int,default=3)
    a.add_argument('--max-cells',type=int,default=9999)
    q=a.parse_args()
    todo=[];data={};used=set()
    O=Path(__file__).resolve().parent/'work'
    stable=P/'xilon_active_balanced'/'work';balanced=(stable/'pair',stable/'geom',P/'xilon_active_relational'/'work'/'axis')
    for i in json.loads((P/'xilon_active_complement'/'receipt.json').read_text())['remaining_ids']:
        h=hashlib.sha256(i.encode()).hexdigest()
        if q.prefix and not any(h.startswith(x) for x in q.prefix):continue
        p=P/'xilon_active_phase'/'work'/(h+'.parent');z=prepare(p);g,j=model_register()[i];D=models(g,j)
        data[i]=(p,z)
        allcells=[(r,k,L,H) for r,row in enumerate(z['grafts']) for k,L,H in front(row)]
        for r,k,L,H in allcells[:q.max_cells]:
            # Prioritize the two non-pure stages, then the largest remaining
            # tail multiplier, then gaps at the boundary of the pure prefix.
            v=next(x for x,(a,b) in enumerate(g) if a!=b)
            axes=sorted([u for u in range(len(g)) if H[u]!=L[u]],key=lambda u:
                     (0 if v-1<=u<=v+3 else 1,abs(u-v),u))
            for ix,u in enumerate(axes[:5]):
                todo.append((i,p,g,j,D,r,k,L,H,u,q.step,balanced[ix%len(balanced)],q.nodes))
    with ThreadPoolExecutor(max_workers=q.workers) as e:
        for i,r,k,u,c,T in e.map(search_job,todo):
            p,z=data[i];print(p.stem,r,k,u,c,flush=True)
            if c[0] or (i,r,tuple(k)) in used:continue
            used.add((i,r,tuple(k)));graft(z['grafts'][r]['proof'],k,T)
            z['pending']-=1
            out=O/(p.stem+'.target')
            tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(z,separators=(',',':'))+'\n');tmp.replace(out)
