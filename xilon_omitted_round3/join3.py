"""Combine independently replayed archives, crediting each head once."""
import argparse,hashlib,json,lzma
from collections import Counter
from pathlib import Path
from scope3 import inputs,PRIOR,sha
def combine(archives,out):
    I,d,K,P=inputs();parts=[];H=[];Q={};X=Counter();L=Counter();Z=Counter()
    for path in archives:
        a=json.loads(path.with_suffix('.receipt').read_bytes());raw=path.read_bytes();h=sha(raw)
        if a['archive_sha256']!=h or a['manifest_sha256']!=d or a['prior_receipt_sha256']!=sha(PRIOR.read_bytes()):
            raise ValueError('replay provenance mismatch')
        H.append(h);A=set();selected=[]
        with lzma.open(path,'rt') as f:
            for l in f:
                r=json.loads(l);k=tuple(map(tuple,r['head'])),r['first']
                if k not in I or k in A or k in K or r['multiplicity']!=I[k]:raise ValueError('archive scope differs')
                A.add(k)
                if k not in Q:
                    Q[k]=l;selected.append(l);Z[r['profile']]+=I[k]
        if len(A)!=a['verified_new_heads'] or sum(I[k] for k in A)!=a['verified_new_configurations']:
            raise ValueError('replayed count differs')
        if selected:parts.append(raw if len(selected)==len(A) else lzma.compress(''.join(selected).encode(),preset=4))
    for k in Q:X[len(k[0])]+=I[k]
    R=I.keys()-(K|Q.keys())
    for k in R:L[len(k[0])]+=I[k]
    keyhash=hashlib.sha256()
    for k in sorted(R):keyhash.update((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode())
    out.write_bytes(b''.join(parts))
    return dict(schema='xilon.omitted.round3.cumulative.v1',manifest_sha256=d,prior_receipt_sha256=sha(PRIOR.read_bytes()),
                archive_sha256=sha(out.read_bytes()),prior_open=P['remaining'],verified_new_heads=len(Q),
                verified_new_configurations=sum(X.values()),remaining=sum(L.values()),verified_cases_by_head_length=dict(X),
                remaining_cases_by_head_length=dict(L),credited_configurations_by_profile=dict(Z),
                source_archives=H,frame_lengths=list(map(len,parts)),remaining_heads=len(R),remaining_scope_sha256=keyhash.hexdigest(),
                verified_outer_nodes=sum(json.loads(l)['nodes'] for l in Q.values()))
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('out',type=Path);a.add_argument('archives',nargs='+',type=Path)
    p=a.parse_args();print(json.dumps(combine(p.archives,p.out),indent=2,sort_keys=True))
