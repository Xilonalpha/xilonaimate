"""Read-only inventory audit for the historical ZIPs in a pinned Git tree.

Archive lists represent historical status claims, not independently
validated proofs. This script credits no exclusion from those lists.
"""
import argparse
from collections import Counter, defaultdict
import csv
import gzip
import hashlib
import io
import json
from pathlib import Path
import sqlite3
import tempfile
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PIN = '06806216187688fe259ccb5cb3109a50bddd9d1c'
TREE = '36fd7d9c4e3c8cec0a3ea3afebdfb598920e38d9'


def need(ok, what):
    if not ok:
        raise ValueError(what)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def id_digest(ids):
    return digest(('\n'.join(sorted(ids)) + '\n').encode())


def readjson(p):
    return json.loads(p.read_bytes())


def csv_registry(source):
    rows = list(csv.DictReader(io.StringIO(source.decode('utf-8-sig'))))
    need(all(r['index'].isdigit() and 'id' in r and 'pondere_formala' in r for r in rows),
         'CSV does not have a keyed graph inventory')
    ids = {r['id']: int(r['pondere_formala']) for r in rows}
    idx = {int(r['index']) for r in rows}
    need(len(ids) == len(idx) == len(rows), 'duplicate ID or index in CSV')
    statuses = Counter(r.get('statut', '(delta only)') for r in rows)
    S = {r['id'] for r in rows if r.get('statut') == 'EXCLUS'}
    C = {r['id'] for r in rows if r.get('statut') == 'EXCLUS_CU_CLIFT'}
    return ids, idx, statuses, S, C


def read_sqlite(db):
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro&immutable=1', uri=True) as conn:
        need(conn.execute('PRAGMA integrity_check').fetchall() == [('ok',)], 'failed SQLite integrity_check')
        G = set(x[0] for x in conn.execute('select id from graphs'))
        D = dict(conn.execute('select id, weight from configs'))
        need({x.rsplit(':',1)[0] for x in D} == G, 'SQLite configs/graphs inventory differs')
        return D, len(G)


def verify_formal_weights(D):
    shapes={}
    by_color=Counter()
    for ident,w in D.items():
        graph,color=ident.rsplit(':',1)
        need(color in '123456789' and len(color)==1,'unsupported retained-rise phase')
        g=tuple(map(tuple,json.loads(graph)))
        need(len(g)==11 and all(0<=q<=p<i for i,(p,q) in enumerate(g,1)),
             'unsupported retained-operation graph')
        if graph not in shapes:
            H=[1]
            for p,q in g:H.append(H[p]+H[q])
            shapes[graph]=H[-1]
        need(shapes[graph]==w, 'formal weight fails exact recurrence')
        by_color[color]+=1
    return by_color


def active_files():
    A = readjson(ROOT/'xilon_proof_engine/cumulative/receipt.json')['upper_by_id']
    for f in ('receipt.json','batch-receipt.json','mass-receipt-2.json'):
        for i in readjson(ROOT/'xilon_sorted_rises'/f)['newly_proved_ids']:
            A.pop(i,None)
    need(len(A) == 74, 'unexpected prior active scope')
    P = set(readjson(ROOT/'xilon_exhaustivity_live/recovered-files-wave/priority-receipt.json')['verified_ids'])
    need(len(P) == 1 and P <= A.keys(), 'priority scope is not a new whole case')
    return set(A), set(A)-P, P


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--tree',type=Path,required=True,help='pinned GitHub recursive tree response')
    p.add_argument('--zips',type=Path,required=True,help='archive bytes stored as <Git blob SHA-1>.zip')
    p.add_argument('--manifest',type=Path,required=True,help='replayed v2 omitted inventory JSONL')
    a = p.parse_args()
    tree = readjson(a.tree)
    need(not tree['truncated'], 'partial repository tree')
    need(tree['sha']==TREE, 'wrong pinned root tree')
    aliases = defaultdict(list)
    for x in tree['tree']:
        if x.get('type')=='blob' and x['path'].lower().endswith('.zip'):
            aliases[x['sha']].append((x['path'],x['size']))
    need(aliases,'no GitHub ZIPs')
    refined, _, _, base_closed, base_cond = csv_registry((ROOT/'xilon_commute/registru.csv').read_bytes())
    original_db=(ROOT/'xilon_inputs/XILONAI/xilon411/checkpoint410.sqlite')
    if original_db.is_file(): db_sha=digest(original_db.read_bytes())
    else: db_sha='fab3569d91067f4bceaf6b08d5b6e31e7996bbd89c7e0a5cfbed350784acd6ba'
    data, graphs = None, None
    raw_hist=(ROOT/'xilon_history_audit/history.json.gz').read_bytes()
    hist=set(json.loads(gzip.decompress(raw_hist))['records'])
    active_before, active_after, priority = active_files()
    need(active_before <= refined.keys()-base_closed, 'active register outside source CSV')
    all_closed=set(); all_cond=set(); arc={}; ledgers={}; csvs={}; db_members=[]
    paired_csvs=0
    stale_delta=[]
    for h,paths in sorted(aliases.items()):
        blob=(a.zips/(h+'.zip')).read_bytes()
        header=f'blob {len(blob)}\0'.encode()
        need(hashlib.sha1(header+blob).hexdigest()==h and all(n==len(blob) for _,n in paths),
             'Git blob mismatch: '+paths[0][0])
        arc[h]={'paths':sorted(p for p,_ in paths),'sha256':digest(blob),'members':0}
        with ZipFile(io.BytesIO(blob)) as z:
            seen=set()
            local_ledgers={}
            local_csvs={}
            for item in z.infolist():
                if item.is_dir():continue
                name=item.filename
                need(name not in seen,'duplicate ZIP member: '+name);seen.add(name)
                m=name.lower()
                if not m.endswith(('/ledger.json','.csv','.sqlite','.db','.sqlite3')):continue
                contents=z.read(item)
                member=f'{h}:{name}'
                if m.endswith(('.sqlite','.db','.sqlite3')):
                    d=digest(contents)
                    need(d==db_sha,'noncanonical SQLite in ZIP: '+member)
                    if data is None:
                        with tempfile.TemporaryDirectory() as tmp:
                            t=Path(tmp)/'checkpoint.sqlite'
                            t.write_bytes(contents)
                            data,graphs=read_sqlite(t)
                    db_members.append(member)
                elif m.endswith('/ledger.json'):
                    J=json.loads(contents)
                    C=set(J.get('excluded_ids',[]));K=set(J.get('conditional_only_ids',[]))
                    D=set(J.get('new_excluded_ids',[]))
                    need(len(C)==len(J.get('excluded_ids',[])) and len(K)==len(J.get('conditional_only_ids',[]))
                         and len(D)==len(J.get('new_excluded_ids',[])), 'duplicate ledger IDs: '+member)
                    need(J.get('database_sha256',db_sha)==db_sha and C<=refined.keys() and K<=refined.keys()
                         and not C&K and D<=C, 'archive ledger scope mismatch: '+member)
                    need(J.get('cumulative_excluded',len(C))==len(C) and J.get('conditional_extra',len(K))==len(K),
                         'archive cumulative count mismatch: '+member)
                    if 'new_excluded_ids' in J and len(D)!=J.get('new_excluded',len(D)):
                        stale_delta.append({'member':member,'declared':J['new_excluded'],'ids':len(D)})
                    ledgers[member]={'sha256':digest(contents),'independent_status_claims':len(C),
                        'conditional_only_status_claims':len(K),'recent_ids_length':len(D),
                        'claim_active_overlap':len(C&active_after),'conditional_active_overlap':len(K&active_after)}
                    all_closed.update(C);all_cond.update(K)
                    local_ledgers[str(Path(name).parent)]=(C,K)
                elif m.endswith('.csv'):
                    ids,idx,states,S,K=csv_registry(contents)
                    need(ids.keys()<=refined.keys() and all(refined[i]==v for i,v in ids.items()),
                         'CSV ID or formal weight mismatch: '+member)
                    if len(ids)==len(refined):
                        need(idx==set(range(1,len(ids)+1)), 'malformed full registry index sequence: '+member)
                        directory=str(Path(name).parent)
                        need(directory not in local_csvs,'multiple full registries in one archive directory')
                        local_csvs[directory]=(S,K)
                    csvs[member]={'sha256':digest(contents),'rows':len(ids),'statuses':dict(states)}
                    all_closed.update(S);all_cond.update(K)
            arc[h]['members']=len(seen)
            for directory in local_csvs.keys()&local_ledgers.keys():
                need(local_csvs[directory]==local_ledgers[directory],
                     'CSV status disagrees with matching ledger: '+directory)
                paired_csvs+=1
    need(data is not None, 'no original SQLite in archive collection')
    by_color=verify_formal_weights(data)
    need(refined.keys()<=data.keys() and set(data)-set(refined)==hist and all(data[i]==v for i,v in refined.items()),
         'latest registry/SQLite/history partition mismatch')
    need(all_closed<=base_closed, 'archive includes statuses not already in latest independent-status register')
    manifest=a.manifest.read_bytes()
    expected=readjson(ROOT/'xilon_exhaustivity_live/receipt-doublings.json')['omitted_open_sha256']
    need(digest(manifest)==expected,'omitted manifest digest mismatch')
    absent=set()
    for line in manifest.splitlines():
        G,(j,r)=json.loads(line)
        need(len(G)==11 and 2<=j<r<=11,'malformed omitted record')
        t=(json.dumps(G,separators=(',',':')),j,r)
        need(t not in absent,'duplicate phase-labelled omitted record')
        absent.add(t)
        if r==11:need(f'{t[0]}:{j-1}' not in data,'omitted record overlaps raw SQLite')
    return {'schema':'xilon.archive.database-reconciliation.v1','repository_pin':PIN,'repository_tree_sha1':tree['sha'],
        'scope':'status inventory only; no certificate imported or new closure credited',
        'archive_paths':sum(len(v) for v in aliases.values()),'unique_zip_blobs':len(aliases),
        'zip_members':sum(x['members'] for x in arc.values()),'archives':arc,
        'database':{'sha256':db_sha,'sqlite_members':sorted(db_members),'integrity_check':'ok',
                    'config_counts_by_phase_label':dict(by_color),'formal_weights_recomputed':len(data),
                    'graph_rows':graphs,'config_ids':len(data),'raw_minus_refined_ids_sha256':id_digest(hist)},
        'currents':{'refined_config_ids':len(refined),'historical_removals':len(hist),
                    'omitted_original_exact_phase_ids':len(absent),'omitted_original_manifest_sha256':expected,
                    'omitted_terminal_ids_disjoint_from_database':sum(r==11 for _,_,r in absent),
                    'active_after_priority':len(active_after),'latest_independent_statuses':len(base_closed),
                    'latest_conditional_statuses':len(base_cond)},
        'archive_status_union':{'independent_status_claims':len(all_closed),'conditional_status_claims':len(all_cond),
            'independent_overlap_active':len(all_closed&active_after),'conditional_overlap_active':len(all_cond&active_after),
            'independent_overlap_historical':len(all_closed&hist),'conditional_overlap_historical':len(all_cond&hist),
            'independent_outside_latest_statuses':len(all_closed-base_closed),
            'only_conditional_active_ids':sorted(all_cond&active_after),'priority_recertified_ids':sorted(all_cond&priority),
            'independent_ids_sha256':id_digest(all_closed),'conditional_ids_sha256':id_digest(all_cond)},
        'ledgers':ledgers,'csv_registries':csvs,'matched_full_registry_ledger_pairs':paired_csvs,
        'stale_delta_snapshots':stale_delta}


if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
