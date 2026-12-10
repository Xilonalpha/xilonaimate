"""Proof replay for the two active cases with one outstanding sorted slice."""
import argparse,lzma,json,sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor,as_completed
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_sorted_rises'))
from mass import inputs,parse_sources,combined_tasks,materialize,read_records,replay_cover
import check_head
import hashlib

TARGETS=(
 '[[0,0],[1,1],[2,2],[3,3],[4,4],[5,5],[6,4],[6,5],[8,7],[9,9],[10,10]]:6',
 '[[0,0],[1,1],[2,2],[3,3],[4,4],[5,5],[6,6],[7,7],[8,6],[8,7],[10,9]]:8')
DONE=('closed','cover','linear','engine','early-order')

def need(ok,msg):
    if not ok:raise ValueError(msg)
def digest(b):return hashlib.sha256(b).hexdigest()
def key(r):return r['id'],r['prefix'],tuple(r['bin'])
def pack(r):return json.dumps(r,separators=(',',':'))
def opts():
    a=inputs().parse_args(['--ledger',str(ROOT/'xilon_commute'/'registru.csv')])
    a.coarse=False;a.only=list(TARGETS);return a

def freeze(a):
    files=sorted(p for p in (ROOT/'xilon_sorted_rises/work_batches').glob('*/*.jsonl') if p.parent.name!='family_early')
    D=parse_sources(files)
    for p in a.extra:
        r=json.loads(p.read_bytes())
        if r['status'] in DONE:D[key(r)]=r
    S=list(combined_tasks(opts(),D)); C=Counter();L=[]
    a.out.mkdir(exist_ok=True)
    from contextlib import ExitStack
    with ExitStack() as st:
        handles=[st.enter_context(lzma.open(a.out/f'pack-{k:02}.xz','wt',preset=3)) for k in range(8)]
        for ix,(K,g,j,s,R) in enumerate(S):
            r=D.get(K)
            if r is None or r['status'] not in DONE:L.append([K,g,j,s,R]);continue
            r=materialize(r);handles[ix%8].write(pack(r)+'\n');C[K[0]]+=1
    print(json.dumps(dict(found=dict(C),open_slices=[r[0] for r in L]),sort_keys=True,indent=2))

def sortable_prefix(g,j,R):
    n=len(g);use=Counter(p for parents in g for p in set(parents))
    m=0
    while m<j-1 and g[m]==(m,m) and (m==0 or use[m]==1):m+=1
    need(m>=2,'not a sortable initial pure block')
    for row,rhs in R:
        if not any(row[t] for t in range(m)):continue
        support=[(t,x) for t,x in enumerate(row) if x]
        need(len(support)==1 and support[0][0]<m and support[0][1]==-1
             and rhs in (-1,0),'initial block constrained asymmetrically')
    D=R+[(tuple(int(i==t)-int(i==t+1) for i in range(n)),0) for t in range(m-1)]
    return m,D


def descending_terminal(g,j,s,R):
    n=len(g);B=tuple(range(s,n))
    need(len(B)>=2 and s>=j and all(g[t]==(t,t) for t in B),'not a pure late block')
    ascending={tuple(int(i==t)-int(i==t+1) for i in range(n)) for t in B[:-1]}
    negative={tuple(-int(i==t) for i in range(n)) for t in B}
    D=[]
    for row,rhs in R:
        if not any(row[t] for t in B):D.append((row,rhs));continue
        need((row in ascending and rhs==0) or (row in negative and rhs in (-1,0)),
             'terminal block constrained asymmetrically')
    D.extend((tuple(-int(i==t) for i in range(n)),-1) for t in B)
    D.extend((tuple(int(i==t+1)-int(i==t) for i in range(n)),0) for t in B[:-1])
    return D


def replay_entry(g,j,s,R,r):
    check_head.HEAD_PREFIX_LIMIT=80 if r.get('long_prefix') else 16
    if r['status']=='early-order':
        m,D=sortable_prefix(g,j,R)
        need(r['prefix_length']==m and r['nodes']==r['proof']['nodes'],'wrong initial run proof')
        if r.get('terminal_descending'):D=descending_terminal(g,j,s,D);s=len(g)
        z=replay_cover(g,j,s,D,r['proof'])
        z['early-order']+=1
        return z
    return replay_cover(g,j,s,R,r)

def replay_one(u):
    i,jobs=u;N=Counter();per=Counter()
    for (K,g,j,s,R),r in jobs:
        N.update(replay_entry(g,j,s,R,r));per[K[0]]+=1
    return dict(N),dict(per)

def verify(packs):
    data={};H=[]
    for p in packs:
        H.append(digest(p.read_bytes()))
        for r in read_records(p):
            k=key(r);need(k not in data and k[0] in TARGETS,'wrong or duplicate slice')
            data[k]=r
    S=list(combined_tasks(opts(),data));need(len(S)>0,'no input slices')
    checked=[];missing=[];groups=Counter()
    for job in S:
        k,*_=job;groups[k[0]]+=1
        if k not in data:missing.append(k)
        else:checked.append((job,data.pop(k)))
    need(not data,'slice outside the sorted cover')
    G=[[] for _ in range(8)];budget=[0]*8
    for t,r in sorted(checked,key=lambda z:-z[1]['nodes']):
        i=min(range(8),key=budget.__getitem__);G[i].append((t,r));budget[i]+=r['nodes']
    C=Counter();N=Counter()
    with ProcessPoolExecutor(max_workers=8) as ex:
        for nodes,per in ex.map(replay_one,enumerate(G)):
            C.update(nodes);N.update(per)
    need(sum(N.values())==len(checked),'incomplete arithmetic replay')
    approved=sorted(i for i,k in groups.items() if N[i]==k)
    return dict(schema='xilon.73.priority.v1',attempts=len(groups),verified_ids=approved,
                partitions_by_id=dict(groups),exact_slices_by_id=dict(N),open_slices=missing,
                nodes=sum(C.values()),node_types=dict(C),archives=H)
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    q=sub.add_parser('freeze');q.add_argument('out',type=Path);q.add_argument('--extra',nargs='*',type=Path,default=[])
    q=sub.add_parser('verify');q.add_argument('packs',nargs='+',type=Path)
    a=p.parse_args()
    if a.mode=='freeze':freeze(a)
    else:print(json.dumps(verify(a.packs),indent=2,sort_keys=True))
