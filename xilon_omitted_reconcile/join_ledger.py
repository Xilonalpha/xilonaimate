"""Append already replayed archives without double counting families."""
import argparse,hashlib,json,lzma
from collections import Counter
from pathlib import Path
from scope import setup,sha,PRIOR

def merge(paths,out):
    I,d,K,P,_=setup();Q={};H=[];parts=[];profiles=Counter()
    for path in paths:
        X=json.loads(path.with_suffix('.receipt').read_bytes())
        raw=path.read_bytes();h=sha(raw);H.append(h);A=set();selected=[]
        if (X['archive_sha256']!=h or X['manifest_sha256']!=d
                or X['previous_receipt_sha256']!=sha(PRIOR.read_bytes())):
            raise ValueError('replay provenance mismatch')
        with lzma.open(path,'rt') as f:
            for l in f:
                r=json.loads(l);k=tuple(map(tuple,r['head'])),r['first']
                if k not in I or k in A or k in K or r['multiplicity']!=I[k]:raise ValueError('bad archive scope')
                A.add(k)
                if k not in Q:
                    Q[k]=l;profiles[r['profile']]+=I[k];selected.append(l)
        if len(A)!=X['verified_new_heads'] or sum(I[k] for k in A)!=X['verified_new_configurations']:
            raise ValueError('replayed count differs')
        if selected:
            parts.append(raw if len(selected)==len(A) else lzma.compress(''.join(selected).encode(),preset=4))
    C=Counter();L=Counter()
    for g,j in Q:C[len(g)]+=I[g,j]
    for g,j in I.keys()-(K|Q.keys()):L[len(g)]+=I[g,j]
    # Count selected outer nodes, not repeated portfolio or hidden inner work.
    nodes=sum(json.loads(l)['nodes'] for l in Q.values())
    out.write_bytes(b''.join(parts))
    return dict(schema='xilon.omitted.structural-reconcile.cumulative.v1',manifest_sha256=d,
                previous_receipt_sha256=sha(PRIOR.read_bytes()),prior_open=P['remaining'],
                source_archives=H,frame_lengths=list(map(len,parts)),archive_sha256=sha(out.read_bytes()),verified_new_heads=len(Q),
                verified_new_configurations=sum(C.values()),remaining=sum(L.values()),
                remaining_heads=len(I.keys()-(K|Q.keys())),verified_cases_by_head_length=dict(C),
                remaining_cases_by_head_length=dict(L),credited_configurations_by_profile=dict(profiles),
                verified_outer_nodes_selected=nodes)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('archives',nargs='+',type=Path)
    p=a.parse_args();print(json.dumps(merge(p.archives,p.out),indent=2,sort_keys=True))
