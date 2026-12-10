"""Try to strengthen the already proved case to strict weight below 512."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from apply import ROOT,unpack,cert_cap
sys.path.insert(0,str(ROOT/'xilon_sorted_rises'))
from sorted_rises import domain,suffix
from check_head import check
from layer import inputs,trial
from engine import append_split,normalize,farkas_ok,propose
from replay import tables,did_close,symmetry
from cells import setup
from bands import polys


def leaves(parts,g,j,root,tree):
    stack=[('',root,tree)]
    while stack:
        p,R,T=stack.pop()
        if T[0]=='split':
            a,b,k,L,S=T[1:]
            r,s=append_split(R,parts,len(g),a,b,k)
            stack.extend(((p+'1',s,S),(p+'0',r,L)))
        else:yield p,R,T[0]


def contexts(a):
    rows,A,B,C,W=tables(a)
    out=json.loads((ROOT/'xilon_sorted_rises'/'receipt.json').read_text())
    target,=out['newly_proved_ids']
    g,j=rows[target];end=suffix(g,j);n=len(g)
    groups,S=symmetry(g,j)
    if any(min(u)<end<=max(u) for u in groups):
        raise ValueError('incompatible exchange groups')
    R=domain(g,j,end)+S
    H={(x['id'],x['path'],x['child']):x['proof'] for x in unpack(ROOT/'xilon_affine_packets'/'deep.jsonl.gz')}
    F={(x['id'],x['path'],x['child'],x['deeper']):x['tree'] for x in unpack(ROOT/'xilon_token_windows'/'search.jsonl.gz')}
    forms,_,_=setup(g,j)
    for p,Q,tag in leaves(forms,g,j,R,A[target]):
        if tag!='pending':
            yield (p,),g,j,end,Q
            continue
        key=target,p
        T=C[key] if key in C and did_close(C[key]) else B[key]
        for c,E,t in leaves(forms,g,j,Q,T):
            if t!='pending':
                yield (p,c),g,j,end,E
                continue
            key=target,p,c
            d=F.get((*key,None),['pending'])
            b=H.get(key,['pending']) if d[0]=='pending' else d
            for z,G,u in leaves(forms,g,j,E,b):
                if u!='pending':
                    yield (p,c,z),g,j,end,G
                    continue
                q=F.get((*key,z),['pending'])
                for s,V,_ in leaves(forms,g,j,G,q):
                    yield (p,c,z,s),g,j,end,V


def run(a):
    hist={}
    if a.archive:
        for r in unpack(a.archive):
            if r.get('kind')!='leaf':continue
            k=tuple(r['address'])
            if k in hist:raise ValueError('duplicate strict certificate')
            hist[k]=r
    summary=Counter(); memo={}
    for i,(address,g,j,end,R) in enumerate(contexts(a)):
        if i%a.shards!=a.shard:continue
        if not memo:
            memo['trial']=trial(g,j,511,False);memo['P']=polys(g)
        summary['partition']+=1
        Y,p,cap=memo['trial'](R)
        if p:
            summary['ordinary']+=1
            continue
        z,d,base=cert_cap(g,j,Y,memo['P'],-12,True,False)
        if min(z,cap)<=511:
            summary['cumulative_caps']+=1
            summary['closures_from_overlap']+=z<min(base,cap)
            continue
        summary['remaining_to_gmp']+=1
        if a.archive:
            record=hist.pop(address,None)
            if record and record['status']=='closed':
                cert=check(g,j,end,record['proof'],raw=R,threshold=511,strong_final=record.get('zero_window',False))
                if sum(cert.values())!=record['nodes']:
                    raise ValueError('bad strict proof node count')
                summary['GMP_closed']+=1
            elif record and record['status']=='linear':
                if not farkas_ok(normalize(R),len(g),record['multipliers']):
                    raise ValueError('wrong conic certificate')
                summary['linear_closed']+=1
            else:
                summary['pending']+=1
        elif a.binary:
            exact=propose(normalize(R),len(g),True)
            if exact and exact[0]=='farkas':
                print(json.dumps(dict(kind='leaf',address=address,status='linear',
                                      multipliers=exact[1]),separators=(',',':')),flush=True)
                summary['linear_closed']+=1
                continue
            D=' '.join(map(str,(len(g),j,end,*[a for a,b in g],*[b for a,b in g],len(R),*(v for c,b in R for v in (*c,b)))))+'\n'
            v=subprocess.run([str(a.binary),str(a.nodes),'1'],input=D,capture_output=True,text=True,check=True)
            x=json.loads(v.stdout)
            x.update(kind='leaf',address=address,zero_window=a.zero_window)
            print(json.dumps(x,separators=(',',':')),flush=True)
            summary['GMP_closed' if x['status']=='closed' else 'pending']+=1
        else:
            out=dict(kind='leaf',address=address,status='pending',cap=min(cap,z))
            if a.input_hints:out.update(rows=R)
            print(json.dumps(out,separators=(',',':')),flush=True)
            summary['pending']+=1
    if hist:raise ValueError('certificate outside strict proof partition')
    print(json.dumps(dict(kind='receipt',stats=dict(summary),shard=a.shard,shards=a.shards,archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest() if a.archive else None),sort_keys=True),flush=True)

if __name__=='__main__':
    a=inputs()
    a.add_argument('--binary',type=Path)
    a.add_argument('--shard',type=int,default=0)
    a.add_argument('--shards',type=int,default=1)
    a.add_argument('--nodes',type=int,default=1000000)
    a.add_argument('--zero-window',action='store_true')
    a.add_argument('--input-hints',action='store_true')
    run(a.parse_args())
