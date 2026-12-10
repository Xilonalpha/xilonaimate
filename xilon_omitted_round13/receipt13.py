"""Audit closed certificates and compute the exact complement."""
import argparse,hashlib,json,lzma
from collections import Counter
from pathlib import Path
from scope13 import WORK,inputs,key
from screen13 import check

def acknowledge(archive, paths):
    if paths:
        z=check(paths,archive)
    else:
        z=check([archive],WORK/'archive-replay.xz')
        if z['archive_sha256']!=hashlib.sha256(archive.read_bytes()).hexdigest():
            raise ValueError('repacked archive differs')
    I,d,K,P=inputs()
    S={}
    labels=Counter()
    def survey(proof):
        cuts,leaf=proof
        labels.update('mantissa-type-'+str(t[3]) for t in cuts if t[3] in (11,12,13))
        if isinstance(leaf,list) and leaf[0]=='split':
            survey(leaf[3]);survey(leaf[4])
        elif isinstance(leaf,str):labels[leaf]+=1
        else:labels[leaf[0]]+=1
    with lzma.open(archive,'rt') as f:
        for line in f:
            q=json.loads(line);S[key(q)]=q['multiplicity'];survey(q['proof'])
    if len(S)!=z['verified_new_heads'] or sum(S.values())!=z['verified_new_configurations']:
        raise ValueError('archive mismatch after replay')
    R=sorted(I.keys()-K-S.keys())
    data=b''.join((json.dumps([*k,I[k]],separators=(',',':'))+'\n').encode() for k in R)
    if sum(I[k] for k in R)!=z['remaining']:raise ValueError('wrong complement')
    z['remaining_scope_sha256']=hashlib.sha256(data).hexdigest()
    z['remaining_heads']=len(R)
    z['proof_features']={k:labels[k] for k in ('mantissa-type-11','mantissa-type-12','transport-dbm-empty','mantissa-type-13','ratio-empty')}
    return z
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('archive',type=Path);a.add_argument('sources',nargs='*',type=Path);p=a.parse_args()
    print(json.dumps(acknowledge(p.archive,p.sources),indent=2,sort_keys=True))
