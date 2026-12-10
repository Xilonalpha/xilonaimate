"""Exact inherited-box continuation for the pinned 55-case active register."""
import argparse,json,lzma,sys,subprocess
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_priority'))
from family_wave import scope as earlier,models,readjson
from priority_wave import need,digest,pack
from check_head import check
import check_head
from mass import head_line
from xilon_checkpoint_core import flat_box,graft

def scope():
    R=readjson(ROOT/'xilon_active_priority'/'active-registry.json')
    S={i:v for i,v in earlier().items() if i in R['remaining_ids']}
    need(len(S)==55 and S.keys()==set(R['remaining_ids']),'wrong active scope')
    return S

def checksum(ids):return digest(('\n'.join(sorted(ids))+'\n').encode())

def candidate(a):
    S=scope()
    b=json.loads(a.checkpoint.read_bytes());i=b['id'];g,j=S[i];D=models(g,j);n=len(g)
    F={tuple(k):(lo,hi) for k,lo,hi in b['frontier']}
    need(len(F)==len(b['frontier']) and F,'empty or ambiguous frontier')
    p0=ROOT/'xilon_active_priority/work'/b['filename'];need(digest(p0.read_bytes())==b['archive'],'wrong source archive')
    with lzma.open(p0,'rt') as f:
        lines=[l for l in f if digest(l.encode())==b['record']]
    need(len(lines)==1 and json.loads(lines[0])['id']==i,'wrong source record hash')
    check_head.HEAD_PREFIX_LIMIT=80
    grafts=[];open_count=0;C=Counter();prior={}
    if a.resume_delta:
        z=json.loads(a.resume_delta.read_bytes())
        need(z['id']==i and z['base_record']==b['record'] and z['base_archive']==b['archive'],'wrong prior graft')
        for q in z['grafts']:
            path=tuple(q['path'])
            need(path in F and q['box']==list(F[path]) and path not in prior,'wrong saved graft')
            prior[path]=q
    command=[str(a.binary),str(a.nodes),'0','rise-core-affine' if a.affine else 'rise-core']
    with subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        base=head_line(g,j,n,D).rstrip()
        def produce(lo,hi):
            proc.stdin.write(base+' '+flat_box(lo,hi)+'\n');proc.stdin.flush()
            q=json.loads(proc.stdout.readline());Y={}
            V=check(g,j,n,q['proof'],raw=D,threshold=512,initial_box=(lo,hi),frontier=Y)
            need(sum(V.values())==q['nodes'] and ((q['status']=='partial')==bool(Y)),'invalid continuation')
            return q,V,Y
        for path,(lo,hi) in sorted(F.items(),key=lambda z:(len(z[0]),sum(z[1][0]),z[0])):
            if sum(lo)>1200:open_count+=1;continue
            if path in prior:
                q=prior[path];Y={};V=check(g,j,n,q['proof'],raw=D,threshold=512,initial_box=(lo,hi),frontier=Y)
                need(sum(V.values())==q['nodes'],'wrong saved proof count')
                expected=q['nodes']
                for sub,(l,h) in sorted(Y.items(),key=lambda z:(len(z[0]),sum(z[1][0]),z[0])):
                    if sum(l)>1200:continue
                    v,_,_=produce(l,h)
                    q['proof']=graft(q['proof'],sub,v['proof']);expected+=v['nodes']-1
                Y={};V=check(g,j,n,q['proof'],raw=D,threshold=512,initial_box=(lo,hi),frontier=Y)
                need(sum(V.values())==expected,'wrong resumed proof count');q['nodes']=expected
            else:q,V,Y=produce(lo,hi)
            grafts.append(dict(path=path,box=(lo,hi),nodes=q['nodes'],proof=q['proof']))
            open_count+=len(Y);C.update(V)
        proc.stdin.close()
        if proc.wait():raise ValueError('core producer failed')
    print(pack(dict(id=i,base_archive=b['archive'],base_record=b['record'],base_nodes=b['base_nodes'],
                    grafts=grafts,pending=open_count,nodes=sum(C.values()),node_types=dict(C),
                    status='partial' if open_count else 'closed')))

def verify_one(line,entry,S):
    b=json.loads(line);i=b['id'];g,j=S[i];D=models(g,j);n=len(g)
    need(i==entry['id'] and digest(line.encode())==entry['base_record'],'bad cited base record')
    check_head.HEAD_PREFIX_LIMIT=80
    F={};V=check(g,j,n,b['proof'],raw=D,threshold=512,frontier=F)
    need(F and b['status']=='partial' and sum(V.values())==b['nodes']==entry['base_nodes'],'invalid base frontier')
    seen=set();C=Counter();P=0
    for p in entry['grafts']:
        k=tuple(p['path']);box=tuple(map(tuple,p['box']))
        need(k in F and box==F[k] and k not in seen,'invalid coverage of inherited box');seen.add(k)
        Y={};V=check(g,j,n,p['proof'],raw=D,threshold=512,initial_box=box,frontier=Y)
        need(sum(V.values())==p['nodes'],'wrong delta nodes');C.update(V);P+=len(Y)
    P+=len(F.keys()-seen)
    need(P==entry['pending'] and P>=0 and sum(C.values())==entry['nodes'] and dict(C)==entry['node_types']
         and entry['status']==('partial' if P else 'closed'),'wrong delta result')
    return i,b['nodes'],P,dict(C)

def replay_files(base,delta,i,g,j):
    return verify_one(base.read_text(),json.loads(delta.read_bytes()),{i:(g,j)})

def verify(a):
    from tempfile import TemporaryDirectory
    S=scope();M={};H=digest(a.base.read_bytes());T=digest(a.delta.read_bytes())
    ok=set();C=Counter();N=0;F=0
    with TemporaryDirectory() as td:
        tmp=Path(td)
        with lzma.open(a.delta,'rt') as f:
            for l in f:
                r=json.loads(l);i=r['id']
                need(i in S and i not in M,'wrong or duplicate delta')
                p=tmp/(digest(i.encode())+'.delta');p.write_text(l);M[i]=p
        todo=[];seen=set()
        with lzma.open(a.base,'rt') as f:
            for l in f:
                b=json.loads(l);i=b['id']
                need(i in M and i not in seen,'wrong bundle base scope');seen.add(i)
                p=tmp/(digest(i.encode())+'.base');p.write_text(l)
                todo.append((p,M[i],i,*S[i]))
        need(M.keys()==seen and seen,'missing or unused proof')
        with ProcessPoolExecutor(max_workers=8) as ex:
            for t in [ex.submit(replay_files,*u) for u in todo]:
                i,n,p,v=t.result();N+=n;F+=p;C.update(v)
                if not p:ok.add(i)
    R=S.keys()-ok
    return dict(schema='xilon.55.core-frontiers.v1',initial=len(S),attempted=len(seen),certified=len(ok),
                remaining=len(R),new_ids_sha256=checksum(ok),remaining_ids_sha256=checksum(R),
                verified_ids=sorted(ok),base_nodes=N,extension_nodes=sum(C.values()),node_types=dict(C),
                pending=F,base_archive=H,delta_archive=T)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    q=sub.add_parser('produce');q.add_argument('checkpoint',type=Path);q.add_argument('binary',type=Path);q.add_argument('--nodes',type=int,default=14500);q.add_argument('--affine',action='store_true');q.add_argument('--resume-delta',type=Path)
    q=sub.add_parser('verify');q.add_argument('base',type=Path);q.add_argument('delta',type=Path)
    a=p.parse_args()
    if a.mode=='produce':candidate(a)
    else:print(json.dumps(verify(a),indent=2,sort_keys=True))
