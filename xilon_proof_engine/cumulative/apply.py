"""Reopen the frozen token-window frontier, with exact carry certificates."""
from collections import Counter,defaultdict
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'xilon_token_windows'))
from layer import inputs,frontier,trial,unpack,second_pending,tables
from engine import endpoints
from cells import setup
from bands import polys,summarize
from strength import mass_cap
from packets import Packets
from carries import evaluate


def exposed(p):
    stack=[p]
    while stack:
        t=stack.pop()
        if t[0]=='pending':return True
        if t[0]=='split':stack.extend(t[-2:])
    return False


def source(a):
    prev=json.loads((ROOT/'xilon_token_windows'/'receipt.json').read_text())
    target=ROOT/'xilon_token_windows'/'search.jsonl.gz'
    if hashlib.sha256(target.read_bytes()).hexdigest()!=prev['archive_sha256']:
        raise ValueError('bad frozen token-window proof')
    D={(x['id'],x['path'],x['child'],x['deeper']):x['tree'] for x in unpack(target)}
    a.screen=ROOT/'xilon_affine_packets'/'frontier.jsonl.gz'
    a.prior_deep=ROOT/'xilon_affine_packets'/'deep.jsonl.gz'
    a.ranked=False;a.window_only=False
    for i,g,j,p,c,R,old,seed,f in frontier(a):
        top=D.get((i,p,c,None),['pending'])
        if not exposed(top):continue
        parent=old if old is not None and top[0]=='pending' else top
        S=[]
        for path1,Q in second_pending(g,j,R,parent):
            t=D.get((i,p,c,path1),['pending'])
            if not exposed(t):continue
            for path2,Y in second_pending(g,j,Q,t):
                rows,pr,cap=f(Y)
                if cap<=512:continue
                k=(i,p,c,path1,path2)
                S.append((k,Y,rows,cap))
        if S:yield i,g,j,S,prev['upper_by_id'][i]


def floor_positive(ts,H):
    if not ts:return 0
    k=min(e for e,_ in ts)
    if max(e for e,_ in ts)-k<=2048:
        q=sum(v<<(e-k) for e,v in ts)
        return q>>(H-k) if H>=k else q<<(k-H)
    # Disjoint carry bands have disjoint binary supports, so dropping
    # bits below H can be done in each packed positive band separately.
    return sum(v>>(H-e) if H>=e else v<<(e-H) for e,v in summarize(ts)[1])

def packet_ranges(E,graph,P,H):
    memo={}
    def interval(T):
        if T not in memo:
            S=list(E.packed((m,0,1) for m in T))
            up=floor_positive([(u,c) for u,_,c in S],H)
            lo=floor_positive([(l,c) for _,l,c in S if l is not None],H)
            memo[T]=(lo,up)
        return memo[T]
    return [(interval(P[p]),interval(tuple(m|(1<<i) for m in P[q]))) for i,(p,q) in enumerate(graph)]


def cert_cap(graph,j,rows,P,H,compare=False,packet_operands=False):
    ep=endpoints(rows,len(graph))
    if ep is None:return 0,[],0
    lo,hi=ep
    E=Packets(rows,lo,hi,row_strength=True)
    if E.bad:return 0,[],0
    n=len(graph); raw=[1]+[len(q) for q in P[1:]]
    for k in range(1,n+1):
        # The omitted intermediate caps are merely replaced by their
        # formal weight, so no search limitation is a premise.
        if len(P[k])>160 and k not in (j,n-1,n):continue
        atoms=E.atoms(P[k])
        if E.bad:return 0,[],0
        raw[k]=mass_cap(atoms,2 if k==n else int(k>=j))
    intervals=packet_ranges(E,graph,P,H) if packet_operands else None
    if E.bad:return (0,[],0)
    cap,details=evaluate(graph,j,lo,hi,raw,H,details=True,operand_ranges=intervals)
    without=evaluate(graph,j,lo,hi,raw,H,with_windows=False,operand_ranges=intervals)[0] if compare and details else cap
    return cap,details,without


def run(a):
    cert={}
    if a.archive:
        G,*_=tables(a)
        selected=set(list(G)[a.offset:a.offset+a.count])
        for x in unpack(a.archive):
            if x['kind']!='leaf':continue
            key=tuple(x['address'])
            if key[0] not in selected:continue
            if key in cert:raise ValueError('duplicate cell')
            cert[key]=x
    closed_ids=set(json.loads((ROOT/'xilon_sorted_rises'/'receipt.json').read_text())['newly_proved_ids'])
    old_parent=0; settled=0; leaves=0; useful=0; closure=0
    by={}; counts=Counter(); maxgain={}
    for i,g,j,S,upper in source(a):
        old_parent+=1
        if i in closed_ids:
            counts['already_proved_parents']+=1
            continue
        P=polys(g)
        live=False
        U=by.get(i,512)
        for k,r,rows,cap in S:
            leaves+=1
            bound,detail,without=cert_cap(g,j,rows,P,a.scan,a.isolate,a.packet_operands)
            new=min(bound,cap)
            if detail:
                useful+=1
                gain=sum(q['additional'] for q in detail)
                maxgain[i]=max(gain,maxgain.get(i,0))
            if new<min(cap,without):
                counts['tighter_due_to_windows']+=1
                if new<=512<min(cap,without):
                    counts['closed_due_to_windows']+=1
            if new<cap:
                item=dict(kind='leaf',address=list(k),old_limit=cap,new_limit=new,window_witnesses=detail)
                if a.archive:
                    if cert.pop(k,None)!=json.loads(json.dumps(item)):raise ValueError('different cumulative leaf certificate')
                else:print(json.dumps(item,separators=(',',':')),flush=True)
                counts['tighter_leaves']+=1
            if new<=512:
                closure+=1
            else:
                live=True
                U=max(U,min(upper,new))
        settled+=not live
        by[i]=U
    if cert:raise ValueError('certificate refers to an unknown open leaf')
    print(json.dumps(dict(kind='receipt',old_parent_cells=old_parent,prior_case_parents=counts['already_proved_parents'],
        cumulative_parent_closures=settled,leaves_tested=leaves,leaves_with_positive_window=useful,
        tightened_leaves=counts['tighter_leaves'],closed_leaves=closure,
        tighter_due_to_windows=counts['tighter_due_to_windows'],closed_due_to_windows=counts['closed_due_to_windows'],
        upper_by_id=by,max_window_gains=maxgain,
        scan=a.scan,packet_operands=a.packet_operands,offset=a.offset,count=a.count),sort_keys=True),flush=True)


if __name__=='__main__':
    a=inputs()
    a.add_argument('--scan',type=int,default=-16)
    a.add_argument('--isolate',action='store_true')
    a.add_argument('--packet-operands',action='store_true')
    # The source proof cover is certified specifically at 512.
    a=a.parse_args()
    if a.threshold!=512:raise ValueError("the frozen source threshold is 512")
    run(a)
