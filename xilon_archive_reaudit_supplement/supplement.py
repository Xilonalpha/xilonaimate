"""Audit the new archives and reconstruct the exact historical retry scope."""
import argparse
from collections import Counter
import gzip
from io import BytesIO
import json
import lzma
from pathlib import Path
import sys
import zipfile

ROOT=Path(__file__).resolve().parents[1]
for d in ('xilon_archive_reaudit','xilon_archive_reaudit_db'):
    sys.path.insert(0,str(ROOT/d))
from reconcile import active_files, digest, id_digest, need, read_sqlite, readjson
from history_heads import root_scope
from history_retry import records, verify
from physical import classify, hashes, scan_zip

PIN='1029a462cf2a06d28e4d62a58f7fd98fd562792f'
DB=ROOT/'xilon_inputs/XILONAI/xilon411/checkpoint410.sqlite'
HIST=ROOT/'xilon_history_audit/history.json.gz'
OLD=ROOT/'xilon_archive_reaudit_db'

def audit(gitdir,supplement):
    manifest=b''.join(f.read_bytes() for f in sorted((ROOT/'xilon_archive_reaudit').glob('member-manifest.xz.part-*')))
    prior={json.loads(l)['sha256'] for l in lzma.decompress(manifest).splitlines()}
    commit=readjson(gitdir/'commit.json')
    need(commit['sha']==PIN and all(f['status']=='added' for f in commit['files']),'wrong upload')
    raw={}
    for f in commit['files']:
        name=f['filename']; data=(gitdir/name).read_bytes()
        need(hashes(data)[1]==f['sha'],'standalone Git blob mismatch')
        raw[name]=data
    bundle={n:b for n,b in raw.items() if n.endswith('.zip')}
    loose={n:b for n,b in raw.items() if n not in bundle}
    bundle[supplement.name]=supplement.read_bytes()
    reports={};seen=set();UALL=set()
    h=set(json.loads(gzip.decompress(HIST.read_bytes()))['records'])
    db,_=read_sqlite(DB)
    _,active,_=active_files()
    for name,payload in [*bundle.items(),('GitHub standalone',None)]:
        if payload is None:
            fs=loose; desc=dict(kinds=dict(Counter(classify(n,b)[0] for n,b in fs.items())))
        else:
            count,kinds,members=scan_zip(payload)
            need('parse_exception' not in kinds,'invalid archive member')
            with zipfile.ZipFile(BytesIO(payload)) as z:
                fs={i['path']:z.read(i['path']) for i in members}
            desc=dict(sha256=digest(payload),size=len(payload),kinds=kinds)
        desc['files']={n:{'sha256':digest(b),'bytes':len(b)} for n,b in sorted(fs.items())}
        S={digest(v) for v in fs.values()}
        desc.update(file_occurrences=len(fs),unique_contents=len(S),matched_prior_archive_contents=len(S&prior))
        seen.update(S)
        groups={};U=set()
        for n,b in fs.items():
            if not (n.startswith('results') and n.endswith('.json')):continue
            R=json.loads(b)
            if not isinstance(R,dict):continue
            ids=set()
            for field in ('rejected','details'):
                X=R.get(field,[])
                if not isinstance(X,list):continue
                for x in X:
                    if field=='details' and not (isinstance(x,dict) and (x.get('excluded') is True or x.get('status')=='UNSAT')):continue
                    if isinstance(x,str) and x.startswith('[[') and ':' in x:ids.add(x)
                    elif isinstance(x,dict) and isinstance(x.get('id'),str) and x['id'].startswith('[['):ids.add(x['id'])
                    elif isinstance(x,dict) and len(x.get('edges',[]))==11 and 'b' in x:
                        ids.add(json.dumps([sorted(p,reverse=True) for p in x['edges']],separators=(',',':'))+':'+str(x['b']))
            if not ids:continue
            U.update(ids)
            groups[n]=dict(unique_ids=len(ids),in_database=len(ids&db.keys()),historical=len(ids&h),active=len(ids&active),ids_sha256=id_digest(ids))
        UALL.update(U)
        desc['keyed_rejection_reports']=groups
        desc['keyed_union']=dict(ids=len(U),in_database=len(U&db.keys()),historical=len(U&h),active=len(U&active),
                                 ids_sha256=id_digest(U))
        reports[name]=desc
    return dict(schema='xilon.archive.supplement.v1',upload_commit=PIN,occurrences=sum(x['file_occurrences'] for x in reports.values()),
                unique_contents=len(seen),known_prior_archive_contents=len(seen&prior),inputs=reports,credited_from_import=0,
                keyed_union=dict(ids=len(UALL),in_database=len(UALL&db.keys()),historical=len(UALL&h),active=len(UALL&active),ids_sha256=id_digest(UALL)))

def remaining():
    scope,_=root_scope(DB,HIST)
    orig=readjson(OLD/'history-heads-receipt.json')
    p=OLD/'history-heads.xz'
    need(digest(p.read_bytes())==orig['archive_sha256'],'original terminal archive digest')
    seen={r['id'] for r in records(p)}
    need(id_digest(seen)==orig['new_ids_sha256'] and seen<=scope.keys(),'original terminal IDs')
    data=readjson(OLD/'terminal-retry/receipt.json')
    prev=set()
    for i,sha in enumerate(data['archives']):
        b=b''.join(f.read_bytes() for f in sorted((OLD/'terminal-retry').glob(f'pack-{i:02}.xz.part-*')))
        need(digest(b)==sha,'previous retry archive digest')
        ids={json.loads(l)['id'] for l in lzma.decompress(b).splitlines()}
        need(not (seen|prev)&ids and ids<=scope.keys(),'previous retry IDs')
        prev.update(ids)
    need(id_digest(prev)==data['new_ids_sha256'],'previous retry ID digest')
    R={i:scope[i] for i in scope.keys()-(seen|prev)}
    need(id_digest(R)==data['post_retry_ids_sha256'] and len(R)==279,'previous remainder mismatch')
    return R

def terminal(a):
    from concurrent.futures import ProcessPoolExecutor
    scope=remaining()
    counts=Counter();seen=set();shas=[]
    with ProcessPoolExecutor(max_workers=8) as ex:
        for fut in [ex.submit(verify,p,scope) for p in a]:
            ids,C,sha=fut.result()
            need(not seen&ids,'terminal retry duplicate')
            seen.update(ids);counts.update(C);shas.append(sha)
    return dict(schema='xilon.archive.supplement.historical-replay.v1',from_historical=279,
                new_independent_recertifications=len(seen),remaining_historical_removals_to_recertify=len(scope)-len(seen),
                prior_ids_sha256=id_digest(scope),new_ids_sha256=id_digest(seen),remaining_ids_sha256=id_digest(scope.keys()-seen),
                archives=shas,node_types=dict(counts),nodes=sum(counts.values()))

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--audit',nargs=2,type=Path)
    p.add_argument('--plan',action='store_true')
    p.add_argument('--terminal',nargs='+',type=Path)
    a=p.parse_args()
    if a.audit:print(json.dumps(audit(*a.audit),indent=2,sort_keys=True))
    elif a.plan:
        for _,(g,j) in sorted(remaining().items()):print(json.dumps([g,j,1],separators=(',',':')))
    elif a.terminal:print(json.dumps(terminal(a.terminal),indent=2,sort_keys=True))
