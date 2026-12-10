"""Reconcile a second append-only phase batch with the published 27-case register."""
import argparse,json,lzma,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_active_phase'))
from phase_wave import verification,records,recover,need,checksum,digest
PREVIOUS='6d574b7e270a7e5d9a7602044bd34f7bb2b5f0cd5ab868915f3a5a5c988aa64c'
OPEN='28fb8ab5661f40437c2f0cec7f885d3dbca7267344ab43d02c04efa487da4e1f'

def scope():
    file=(ROOT/'xilon_active_phase'/'receipt.json').read_bytes()
    need(digest(file)==PREVIOUS,'wrong previous receipt')
    r=json.loads(file);s=set(r['remaining_ids'])
    need(len(s)==r['remaining']==27 and checksum(s)==OPEN,'wrong follow-up scope')
    return s

def wrap(base,parent,delta):
    R=scope();S={i for i,_ in records(delta)}
    need(S and S<=R,'attempted graph already credited or not in scope')
    from ratio_kernel import activate
    activate()
    q=verification(base,parent,delta)
    N=set(q['new_ids']);need(N<=S,'unattempted case')
    pair=[0]*4
    for _,line in records(delta):
        for _, grafts in json.loads(line)['grafts']:
            for _,p in grafts:
                stack=[p]
                while stack:
                    leaf=stack.pop()[1]
                    if isinstance(leaf,list) and leaf[0]=='split':stack.extend(leaf[3:5])
                    elif isinstance(leaf,list) and leaf[0]=='phase-pair':pair[leaf[1]]+=1
    left=R-N
    return dict(q,schema='xilon.27.phase-portfolio.v1',initial=len(R),remaining=len(left),
                remaining_ids=sorted(left),remaining_ids_sha256=checksum(left),previous_receipt=PREVIOUS,phase_pair_leaves=pair)

def pack(work,delta,only_closed=False,skip=(),select=()):
    R=scope();rows=[]
    for parent in sorted(work.glob('*.parent')):
        z=parent.read_bytes();p=json.loads(z)
        if p['id'] not in R or parent.stem in skip or (select and parent.stem not in select):continue
        cand=None
        for suf in ('out','retry','alt','fresh'):
            f=parent.with_suffix('.'+suf)
            if not f.exists():continue
            n=json.loads(f.read_bytes())
            if only_closed and n['pending']:continue
            if n['pending']>=p['pending']:continue
            if cand is None or n['pending']<cand['pending']:cand=n
        if cand is None:continue
        a=recover(p,cand,digest(z))
        if a['grafts']:rows.append(a)
    need(rows,'empty follow-up bundle')
    with lzma.open(delta,'wt',preset=6) as out:
        for a in rows:out.write(json.dumps(a,separators=(',',':'))+'\n')
    return len(rows)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__);sub=cli.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('verify')
    for s in ('base','parent','delta'):a.add_argument(s,type=Path)
    a=sub.add_parser('pack')
    for s in ('work','delta'):a.add_argument(s,type=Path)
    a.add_argument('--only-closed',action='store_true')
    a.add_argument('--skip',action='append',default=[])
    a.add_argument('--select',action='append',default=[])
    a=cli.parse_args()
    if a.mode=='pack':print(pack(a.work,a.delta,a.only_closed,a.skip,a.select))
    else:print(json.dumps(wrap(a.base,a.parent,a.delta),indent=2,sort_keys=True))
