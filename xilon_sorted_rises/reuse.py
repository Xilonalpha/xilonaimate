"""Use the previously verified terminal-rise cover on the sorted subset."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
from sorted_rises import jobs,domain
from layer import ROOT,inputs,unpack,frontier,trial,second_pending,symmetry
from engine import replay,solve
from check_head import check


def exposed(p):
    stack=[p]
    while stack:
        t=stack.pop()
        if t[0]=='pending':return True
        if t[0]=='split':stack.extend(t[-2:])
    return False


def source(a):
    prev=json.loads((ROOT/'xilon_token_windows'/'receipt.json').read_text())
    path=ROOT/'xilon_token_windows'/'search.jsonl.gz'
    if hashlib.sha256(path.read_bytes()).hexdigest()!=prev['archive_sha256']:
        raise ValueError('wrong terminal-rise cover')
    D={(x['id'],x['path'],x['child'],x['deeper']):x['tree'] for x in unpack(path)}
    target={id:end for id,_,_,end,k,_ in jobs(a) if k==11}
    seen={}
    saved=(a.offset,a.count)
    a.offset,a.count=0,87;a.ranked=False;a.window_only=False
    a.screen=ROOT/'xilon_affine_packets'/'frontier.jsonl.gz'
    a.prior_deep=ROOT/'xilon_affine_packets'/'deep.jsonl.gz' 
    for i,g,j,p,c,R,old,seed,f in frontier(a):
        if i not in target:continue
        root=D.get((i,p,c,None),['pending'])
        if not exposed(root):continue
        base=old if old is not None and root[0]=='pending' else root
        start=target[i]; allrows=domain(g,j,start)
        G,_=symmetry(g,j)
        if any(min(a)<start<=max(a) for a in G):
            raise ValueError('prior exchange group mixes core and tail')
        for path1,Q in second_pending(g,j,R,base):
            t=D.get((i,p,c,path1),['pending'])
            if not exposed(t):continue
            for path2,Y in second_pending(g,j,Q,t):
                if f(Y)[2]<=512:continue
                key=i,p,c,path1,path2
                if key in seen:raise ValueError('repeated pending domain')
                seen[key]=True
                yield key,g,j,Y+allrows,seed,start
    a.offset,a.count=saved


def run(a):
    if a.archive:
        D={}
        for d in unpack(a.archive):
            k=tuple(d['address'])
            if k in D:raise ValueError('duplicate replacement')
            D[k]=d['tree']
    H={}
    if a.gmp_extra:
        for x in unpack(a.gmp_extra):
            k=tuple(x['address'])
            if k in H:raise ValueError('duplicate stronger tree')
            H[k]=x
    ticks=Counter(); covered=Counter(); remained=Counter()
    for key,g,j,R,seed,start in source(a):
        i=key[0];covered[i]+=1
        f=trial(g,j,512,False)
        aug=lambda row,items,n:f(row)[:2]
        if a.archive:
            T=D.pop(key,None)
            if T is None:
                remained[i]+=1;continue
            v=replay(g,j,512,T,root=R,augment=aug)
            if v.get('hit'):raise ValueError('witness above threshold')
            if v.get('pending'):
                x=H.pop(key,None)
                if x is None or x['status']!='closed':
                    remained[i]+=1
                else:
                    q=check(g,j,start,x['proof'],raw=R)
                    if sum(q.values())!=x['nodes']:raise ValueError('bad GMP node count')
                    ticks['gmp_terminal_closed']+=1
                    ticks.update(q)
            ticks.update(v)
        else:
            T,n=solve(g,j,512,seed,a.nodes,root=R,augment=aug,guidance=True)
            print(json.dumps(dict(address=key,tree=T,nodes=n),separators=(',',':')),flush=True)
    if a.archive:
        if D or H:raise ValueError('wrong reopened terminal-rise branches')
        print(json.dumps(dict(covered=dict(covered),remaining=dict(remained),stats=dict(ticks),
            terminal_prefix_closed=sorted(i for i in covered if not remained[i]),
            source_archive_sha256=json.loads((ROOT/'xilon_token_windows'/'receipt.json').read_text())['archive_sha256'],
            archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
            extra_sha256=hashlib.sha256(a.gmp_extra.read_bytes()).hexdigest() if a.gmp_extra else None),indent=2,sort_keys=True))


if __name__=='__main__':
    a=inputs()
    a.add_argument('--nodes',type=int,default=80)
    a.add_argument('--length',type=int,default=11)
    a.add_argument('--gmp-extra',type=Path)
    run(a.parse_args())
