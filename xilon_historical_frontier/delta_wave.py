"""Keep verified partial proofs and replay extensions only on their inherited boxes."""
import argparse,json,lzma
from pathlib import Path
import subprocess
from frontier_wave import jobs,scope,need,digest,proof_state,flat_box,graft,pack
from check_head import check
import check_head
from mass import head_line

def source_record(path,K):
    with lzma.open(path,'rt') as f:
        for l in f:
            r=json.loads(l)
            if (r['rank'],r['cell'],r['sub'])==K:return l,r
    raise ValueError('no source tile')

def read_old_certificate(path,p,scope_info):
    r=json.loads(path.read_text())
    need(r['archive']==digest(p.read_bytes()) and r['hash']==digest(scope_info.encode()),'old receipt does not match')
    return {tuple(k):(tuple(lo),tuple(hi)) for k,lo,hi in r['frontier']}

def candidate(args):
    S=([json.loads(l) for l in args.plan.open()] if args.plan else scope())
    J={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S)}
    K=tuple(args.key);g,j,D=J[K]
    l,r=source_record(args.pack,K)
    need(r['id']==S[K[0]]['id'] and r['status']=='partial','wrong source tile')
    F=read_old_certificate(args.checked,args.pack,l)
    with subprocess.Popen([str(args.binary),str(args.nodes),'0','rise-frontier-long'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        base=head_line(g,j,len(g),D).rstrip()
        # The cached original frontier was checked with the 16-bit certificate mode;
        # only these new grafts are allowed to rely on the longer-prefix rule.
        check_head.HEAD_PREFIX_LIMIT=80
        patches=[];F2={}
        for path,box in sorted(F.items(),key=lambda z:(len(z[0]),sum(z[1][0]),z[0])):
            if sum(box[0])>1200:
                F2[path]=box
                continue
            proc.stdin.write(base+' '+flat_box(*box)+'\n');proc.stdin.flush()
            q=json.loads(proc.stdout.readline()); FF={}
            C=check(g,j,len(g),q['proof'],raw=D,threshold=512,frontier=FF,initial_box=box)
            need(sum(C.values())==q['nodes'] and ((q['status']=='partial')==bool(FF)),'invalid delta proof')
            patches.append(dict(path=path,box=box,nodes=q['nodes'],proof=q['proof']))
            F2.update({path+k:v for k,v in FF.items()})
            print(pack(dict(key=K,path=path,nodes=q['nodes'],pending=len(FF))),file=__import__('sys').stderr,flush=True)
        proc.stdin.close()
        if proc.wait():raise ValueError('producer failed')
    print(pack(dict(key=K,id=r['id'],base_archive=digest(args.pack.read_bytes()),base_record=digest(l.encode()),
                    checked_patches=len(patches),patches=patches,pending=len(F2),
                    status='partial' if F2 else 'closed')))

def verify(args):
    S=scope();J={(i,c,k):(g,j,D) for i,c,k,g,j,D in jobs(S)}
    r=json.loads(args.delta.read_bytes());K=tuple(r['key']);g,j,D=J[K]
    l,b=source_record(args.pack,K)
    need(S[K[0]]['id']==r['id']==b['id'] and digest(l.encode())==r['base_record']
         and digest(args.pack.read_bytes())==r['base_archive'],'wrong cited base tile')
    check_head.HEAD_PREFIX_LIMIT=16
    _,F=proof_state(b,g,j,D)
    check_head.HEAD_PREFIX_LIMIT=80
    seen=set();F2={};nodes=0
    for p in r['patches']:
        path=tuple(p['path']);box=tuple(map(tuple,p['box']))
        need(path in F and box==F[path] and path not in seen,'patch does not cover a certified pending leaf')
        FF={};C=check(g,j,len(g),p['proof'],raw=D,threshold=512,frontier=FF,initial_box=box)
        need(sum(C.values())==p['nodes'],'wrong delta node count')
        nodes+=sum(C.values());seen.add(path);F2.update({path+k:v for k,v in FF.items()})
    F2.update({k:v for k,v in F.items() if k not in seen})
    need(len(seen)==r['checked_patches'] and len(F2)==r['pending']
         and r['status']==('partial' if F2 else 'closed'),'wrong delta status')
    print(pack(dict(key=K,id=r['id'],nodes=nodes,pending=len(F2),status=r['status'])))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    q=sub.add_parser('produce');q.add_argument('pack',type=Path);q.add_argument('checked',type=Path)
    q.add_argument('binary',type=Path);q.add_argument('key',nargs=3,type=int);q.add_argument('--nodes',type=int,default=38000);q.add_argument('--plan',type=Path)
    q=sub.add_parser('verify');q.add_argument('pack',type=Path);q.add_argument('delta',type=Path)
    a=p.parse_args()
    (candidate if a.mode=='produce' else verify)(a)
