"""Reconstruct the 201-ID priority without accepting status-only exclusions."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import json
from pathlib import Path
import tempfile
import sys
ROOT=Path(__file__).resolve().parents[1]
for d in ('xilon_archive_reaudit_supplement','xilon_archive_reaudit_db'):
    sys.path.insert(0,str(ROOT/d))
from supplement import remaining
from reconcile import digest,id_digest,need,readjson
from history_retry import records
from check_head import check
from symmetry import canonical_domain,blocks

def scope():
    R=remaining()
    old=ROOT/'xilon_archive_reaudit_supplement'
    receipt=readjson(old/'terminal-receipt.json')
    certified=set()
    with tempfile.TemporaryDirectory() as td:
        for i,sha in enumerate(receipt['archives']):
            data=b''.join(p.read_bytes() for p in sorted((old/'terminal').glob(f'pack-{i:02}.xz.part-*')))
            need(digest(data)==sha,'changed prior certificate archive')
            f=Path(td)/'prev.xz';f.write_bytes(data)
            I={r['id'] for r in records(f)}
            need(I<=R.keys() and not I&certified,'prior scope mismatch')
            certified |= I
    need(id_digest(certified)==receipt['new_ids_sha256'],'prior credited digest mismatch')
    S={i:R[i] for i in R.keys()-certified}
    need(len(S)==201 and id_digest(S)==receipt['remaining_ids_sha256'],'bad priority scope')
    return S

def verified_pack(path,S):
    seen=set();count=Counter()
    for r in records(path):
        i=r['id'];g=tuple(map(tuple,r['head']));j=r['first']
        need(i not in seen and S.get(i)==(g,j) and r['status']=='closed' and r['multiplicity']==1,'bad record')
        if r['profile']=='terminal-symmetry':
            need(bool(blocks(g,j)),'missing symmetry')
            D=canonical_domain(g,j)
        elif r['profile']=='colored':
            from family_heads import domain
            D=domain(g,'colored',j)
        else:raise ValueError('unsupported profile')
        c=check(g,j,len(g),r['proof'],raw=D,threshold=512)
        need(sum(c.values())==r['nodes'],'wrong exact node count')
        count.update(c);count['@profile:'+r['profile']]+=1;seen.add(i)
    return seen,dict(count),digest(path.read_bytes())

def replay(paths):
    S=scope()
    seen=set();count=Counter();hashes=[]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for result in [ex.submit(verified_pack,p,S) for p in paths]:
            I,C,H=result.result(); need(not I&seen,'duplicate certificate')
            seen.update(I);count.update(C);hashes.append(H)
    by={k[9:]:count.pop(k) for k in list(count) if k.startswith('@profile:')}
    return dict(schema='xilon.201-priority.v1',by_profile=by,initial=201,certified=len(seen),remaining=len(S)-len(seen),
                new_ids_sha256=id_digest(seen),remaining_ids_sha256=id_digest(S.keys()-seen),
                remaining_by_first_rise=dict(sorted(Counter(S[i][1] for i in S.keys()-seen).items())),
                archives=hashes,nodes=sum(count.values()),node_types=dict(count))

def after_this_wave():
    S=scope()
    here=Path(__file__).parent
    receipt=readjson(here/'receipt.json')
    A=set()
    with tempfile.TemporaryDirectory() as td:
        for i,sha in enumerate(receipt['archives']):
            data=b''.join(p.read_bytes() for p in sorted((here/'certificates').glob(f'pack-{i:02}.xz.part-*')))
            need(digest(data)==sha,'changed priority archive')
            f=Path(td)/'wave.xz';f.write_bytes(data)
            I={r['id'] for r in records(f)}
            need(I<=S.keys() and not A&I,'changed priority scope')
            A.update(I)
    need(id_digest(A)==receipt['new_ids_sha256'] and len(A)==receipt['certified'],'changed priority IDs')
    T={i:S[i] for i in S.keys()-A}
    need(id_digest(T)==receipt['remaining_ids_sha256'] and len(T)==receipt['remaining'],'wrong remainder')
    return T

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--plan',action='store_true')
    p.add_argument('--remainder',action='store_true')
    p.add_argument('--verify',nargs='+',type=Path)
    a=p.parse_args()
    if a.plan or a.remainder:
        for i,(g,j) in sorted((after_this_wave() if a.remainder else scope()).items()):print(json.dumps([g,j,1],separators=(',',':')))
    else:print(json.dumps(replay(a.verify),indent=2,sort_keys=True))
