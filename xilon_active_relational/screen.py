"""Search exact relational partitions at the current open leaf boxes."""
import argparse,json,subprocess
from itertools import combinations
from collections import Counter
from functools import lru_cache
from pathlib import Path
import round17
from round20 import prepare
from propose import front
from core_wave import head_line,models,flat_box
from ratio_screen import model_register
from check_head import difference_paths
from xilon_checkpoint_core import graft
from relation_kernel import cases

@lru_cache(maxsize=1024)
def shift_gain(g,i,k,d):
    # For generation only: estimate the possible reduction in binary weight
    # after grouping terms whose exponents coincide under g_i-g_k=d.
    P=[(0,)]
    for v,(a,b) in enumerate(g):P.append(P[a]+tuple(m|(1<<v) for m in P[b]))
    B=Counter();u=1<<i;v=1<<k;shift=max(0,d);tag=u|v
    for m in P[-1]:
        r=int(bool(m&u));s=int(bool(m&v))
        B[(m&~tag,r+s)]+=1<<(shift-r*d)
    return len(P[-1])-sum(z.bit_count() for z in B.values())

def candidates(g,D,lo,hi,rank_mode='local'):
    A=difference_paths(tuple(D),len(g))
    q=[]
    for i,k in combinations(range(len(g)),2):
        if hi[i]==lo[i] or hi[k]==lo[k]:continue
        L=None if hi[k] is None else lo[i]-hi[k]
        H=None if hi[i] is None else hi[i]-lo[k]
        if A is not None:
            if A[k][i] is not None:L=max(L,-A[k][i]) if L is not None else -A[k][i]
            if A[i][k] is not None:H=min(H,A[i][k]) if H is not None else A[i][k]
        if L is not None and H is not None and L>=H:continue
        near=lo[i]-lo[k]
        for d in (0,-1,1):
            if (L is not None and d<L) or (H is not None and d>H):continue
            pure=int(g[i]==(i,i))+int(g[k]==(k,k))
            rank=(abs(near-d)-2*pure,abs(d),abs(i-k),i,k)
            if rank_mode=='collision':rank=(-shift_gain(tuple(g),i,k,d),)+rank
            q.append((rank,(i,k,d)))
    return [t for _,t in sorted(q)]

def trial(parent,binary,nodes,limit,rank,out):
    p=prepare(parent)
    g,j=model_register()[p['id']]
    D=models(g,j);n=len(g);hits=0;tried=0
    with subprocess.Popen([str(binary.resolve()),str(nodes),'0','rise-core-phase'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        def make(rows,lo,hi):
            line=head_line(g,j,n,[*D,*rows]).rstrip()
            proc.stdin.write(line+' '+flat_box(lo,hi)+'\n');proc.stdin.flush()
            return json.loads(proc.stdout.readline())
        for r in p['grafts']:
            for key,lo,hi in list(front(r)):
                for t in candidates(g,D,lo,hi,rank)[:limit]:
                    tried+=1;children=[]
                    for rows in cases(n,*t):
                        z=make(rows,lo,hi)
                        if z['status']!='closed':break
                        children.append(z['proof'])
                    if len(children)==3:
                        graft(r['proof'],key,[[],['rel-cover',*t,children]])
                        hits+=1;break
        proc.stdin.close()
        if proc.wait():raise ValueError('bad producer exit')
    p['pending']-=hits
    print(parent.stem,tried,hits,p['pending'],flush=True)
    if hits:
        dst=parent.with_suffix('.'+out);tmp=dst.with_suffix('.'+out+'.tmp')
        tmp.write_text(json.dumps(p,separators=(',',':'))+'\n');tmp.replace(dst)
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('binary',type=Path)
    a.add_argument('--nodes',type=int,default=9500);a.add_argument('--limit',type=int,default=9)
    a.add_argument('--rank',choices=('local','collision'),default='local')
    a.add_argument('--out',choices=('rel','collision'),default='rel')
    q=a.parse_args();trial(q.parent,q.binary,q.nodes,q.limit,q.rank,q.out)
