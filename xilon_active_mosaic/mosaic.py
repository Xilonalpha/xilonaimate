"""Combine independently proposed subtrees by exact inherited checkpoint path."""
import argparse,json,lzma,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_phase_followup'))
from phase_portfolio import wrap,scope as scope27
from phase_wave import recover,records,need,digest,checksum
PREVIOUS='d3256f0eda540ee2b98b802624886a3e81920dbad5a39760969f865286b24708'
SUFFIXES=('out','alt','fresh','wave','next','blend','overlay','finish')

def scope():
    raw=(ROOT/'xilon_active_phase_followup'/'receipt.json').read_bytes()
    need(digest(raw)==PREVIOUS,'wrong 23-case receipt')
    j=json.loads(raw);S=set(j['remaining_ids'])
    need(len(S)==23 and S<=scope27(),'wrong 23-case scope')
    return S

def tree_counts(p):
    stack=[p];pending=nodes=paired=0
    while stack:
        leaf=stack.pop()[1];nodes+=1
        if leaf=='pending':pending+=1
        elif isinstance(leaf,list) and leaf[0]=='split':stack.extend(leaf[3:5])
        elif isinstance(leaf,list) and leaf[0]=='phase-pair':paired+=1
    return pending,nodes,paired

def join(left,right):
    """Combine alternatives only on identical trace and exact split geometry."""
    x,y=left[1],right[1]
    if (left[0]==right[0] and isinstance(x,list) and isinstance(y,list)
            and x[0]==y[0]=='split' and x[:3]==y[:3]):
        return [left[0],x[:3]+[join(x[3],y[3]),join(x[4],y[4])]]
    def order(p):
        a,b,c=tree_counts(p)
        return a,-c,b
    return min((left,right),key=order)

def fuse(parent,variants):
    o=json.loads(parent);H=digest(parent)
    M={}
    for line in variants:
        n=json.loads(line);q=recover(o,n,H)
        for root,edits in q['grafts']:
            for cell,p in edits:
                key=tuple(root),tuple(cell)
                M[key]=join(M[key],p) if key in M else p
    by={};pending=o['pending'];n=0;paired=0
    for (r,k),p in sorted(M.items()):
        P,N,C=tree_counts(p);NC=-C
        # With one old pending leaf, keeping an expanded proof with many
        # new pending leaves isn't necessarily an improvement. Keep it
        # only when it also carries a concrete new ratio certificate.
        if P>1 and NC==0:continue
        pending+=P-1;paired-=NC;n+=N
        by.setdefault(r,[]).append([k,p])
    return dict(id=o['id'],parent_record=H,grafts=list(by.items()),reported=pending),n,paired

def pack(work,output,selected=(),only_closed=False):
    S=scope()
    with lzma.open(output,'wt',preset=6) as out:
        for p in sorted(work.glob('*.parent')):
            if selected and p.stem not in selected:continue
            raw=p.read_bytes();i=json.loads(raw)['id']
            if i not in S:continue
            sources=[p.with_suffix('.'+x) for x in SUFFIXES]
            sources=[q for q in sources if q.is_file()]
            if not sources:continue
            r,n,k=fuse(raw,(q.read_bytes() for q in sources))
            if r['grafts'] and (not only_closed or not r['reported']):
                out.write(json.dumps(r,separators=(',',':'))+'\n')
                print(p.stem,r['reported'],n,k,flush=True)

def verification(base,parent,delta):
    R=scope();S={i for i,_ in records(delta)}
    need(S and S<=R,'attempted graph not in 23-case scope')
    q=wrap(base,parent,delta);N=set(q['new_ids']);need(N<=S,'unattempted new credit')
    L=R-N
    return dict(q,schema='xilon.23.frontier-mosaic.v1',initial=len(R),remaining=len(L),
                remaining_ids=sorted(L),remaining_ids_sha256=checksum(L),previous_receipt=PREVIOUS)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);sub=a.add_subparsers(dest='mode',required=True)
    b=sub.add_parser('verify')
    for s in ('base','parent','delta'):b.add_argument(s,type=Path)
    b=sub.add_parser('pack')
    for s in ('work','delta'):b.add_argument(s,type=Path)
    b.add_argument('--select',action='append',default=[])
    b.add_argument('--only-closed',action='store_true')
    o=a.parse_args()
    if o.mode=='pack':pack(o.work,o.delta,o.select,o.only_closed)
    else:print(json.dumps(verification(o.base,o.parent,o.delta),indent=2,sort_keys=True))
