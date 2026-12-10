"""Read-only, byte-complete audit of the pinned historical ZIP collection."""
from argparse import ArgumentParser
import ast
from collections import Counter
import csv
import gzip
import hashlib
from io import BytesIO,StringIO
import json
from pathlib import Path,PurePosixPath
import zipfile


def hashes(data):
    return hashlib.sha256(data).hexdigest(),hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()


def classify(name,data,nested=0):
    ext=PurePosixPath(name).suffix.lower()
    if ext=='.zip':
        if nested>=3:raise ValueError('unexpected nested archive depth')
        return 'nested_zip', scan_zip(data,nested+1)[0]
    if ext=='.gz':
        with gzip.GzipFile(fileobj=BytesIO(data)) as g:
            raw=g.read(96*1024*1024+1)
        if len(raw)>96*1024*1024:raise ValueError('unexpected gzip expansion')
        cl,n=classify(name[:-3],raw,nested)
        return 'gzip_'+cl,n
    if ext=='.json':
        o=json.loads(data); return 'json',len(o) if isinstance(o,(dict,list)) else 1
    if ext=='.jsonl':
        return 'jsonl',sum(1 for l in data.splitlines() if l.strip() and (json.loads(l) is not ...))
    if ext=='.csv':
        reader=csv.reader(StringIO(data.decode('utf-8-sig')),strict=True)
        return 'csv',sum(1 for _ in reader)
    if ext=='.py':
        ast.parse(data.decode('utf-8-sig'),filename=name)
        return 'python_syntax',None
    if ext in ('.sqlite','.db','.sqlite3') or data.startswith(b'SQLite format 3\x00'):
        if not data.startswith(b'SQLite format 3\x00'):raise ValueError('wrong SQLite header')
        return 'sqlite_header',None
    if ext in ('.md','.txt','.smt2','.sh','.tex','.json5','.tla','.yaml','.yml','.toml','.proof'):
        s=data.decode('utf-8-sig')
        return 'text_'+ext[1:],len(s.splitlines())
    return 'opaque_'+(ext[1:] or 'none'),None


def scan_zip(data,nested=0):
    members=[]; seen=set();counts=Counter()
    with zipfile.ZipFile(BytesIO(data)) as f:
        for i in f.infolist():
            if i.is_dir():continue
            if (i.filename in seen or PurePosixPath(i.filename).is_absolute()
                or '..' in PurePosixPath(i.filename).parts):
                raise ValueError(f'unsafe or duplicate entry: {i.filename}')
            if i.file_size>100*1024*1024:raise ValueError('unexpected member size')
            seen.add(i.filename)
            raw=f.read(i) # zipfile verifies CRC for every read
            digest=hashlib.sha256(raw).hexdigest()
            try:kind,n=classify(i.filename,raw,nested)
            except (UnicodeError,ValueError,SyntaxError,csv.Error) as e:
                kind,n='parse_exception',str(e)
            r=dict(path=i.filename,bytes=len(raw),sha256=digest,kind=kind)
            if n is not None:r['count_or_issue']=n
            members.append(r);counts[kind]+=1
    return len(members),dict(counts),members


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('pinned_tree',type=Path);p.add_argument('zips',type=Path)
    p.add_argument('--members',type=Path,required=True)
    a=p.parse_args()
    tree=json.loads(a.pinned_tree.read_text())
    if tree['truncated']:raise ValueError('partial repository tree')
    groups={}
    for e in tree['tree']:
        if e['type']=='blob' and e['path'].endswith('.zip'):
            groups.setdefault(e['sha'],[]).append(e['path'])
    audits=[];types=Counter();seen=set()
    with a.members.open('x') as out:
        for blob,paths in sorted(groups.items()):
            raw=(a.zips/(blob+'.zip')).read_bytes()
            sha,h=hashes(raw)
            if h!=blob:raise ValueError('pinned blob digest mismatch')
            n,c,M=scan_zip(raw)
            for record in M:
                seen.add(record['sha256'])
                out.write(json.dumps(dict(archive_sha256=sha,**record),ensure_ascii=False,sort_keys=True)+'\n')
            types.update(c);audits.append(dict(paths=sorted(paths),git_blob=blob,sha256=sha,bytes=len(raw),members=n))
    summary=dict(tree_sha=tree['sha'],repository_paths=sum(len(v) for v in groups.values()),unique_archives=len(groups),
                 archives=audits,members=sum(types.values()),unique_member_contents=len(seen),member_kinds=dict(types),
                 manifest_sha256=hashlib.sha256(a.members.read_bytes()).hexdigest())
    print(json.dumps(summary,ensure_ascii=False,sort_keys=True,indent=2))
