"""Transfer exact witnesses from the original authenticated archive ledger."""
import argparse,hashlib,io,json,lzma,re
from collections import defaultdict
from pathlib import Path
from scope14 import ROOT,WORK,inputs,key
from wide_scan import all_paths

HEAD=re.compile(rb'"head":\s*(\[\s*\[\d+\s*,\s*\d+\s*\](?:\s*,\s*\[\d+\s*,\s*\d+\s*\])*\s*\]).{0,30}?"first":\s*(\d+)')
FAMILY=ROOT/'xilon_exhaustivity_live'
REC=ROOT/'xilon_archive_reaudit_methods'
A=json.loads((REC/'mantissa-receipt.json').read_bytes())['all_archive_sha256']
GOOD=set(A)

def archives():
    seen=set()
    for folder in [FAMILY,FAMILY/'next-wave',FAMILY/'third-wave',FAMILY/'fourth-wave',FAMILY/'fifth-wave',FAMILY/'sixth-wave',FAMILY/'recovered-files-wave',REC]:
        local=[(x,x.read_bytes()) for x in sorted(folder.glob('*.xz'))]
        group=defaultdict(list)
        for x in sorted(folder.glob('*.xz.part-*')):group[x.name.split('.part-',1)[0]].append(x)
        local.extend((folder/k,b''.join(x.read_bytes() for x in files)) for k,files in group.items())
        for path,raw in local:
            h=hashlib.sha256(raw).hexdigest()
            if h in GOOD and h not in seen:
                seen.add(h);yield path,raw

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);o=a.parse_args()
    I,_,_,_=inputs()
    E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W=defaultdict(list)
    for g,j in I:
        if (g,j) in E:continue
        for h,p in all_paths(g,j):W[h,j].append((g,p))
    print(dict(indexed=len(W)),flush=True)
    records={};local_found=0
    for path,raw in archives():
        kept=0
        for line in lzma.LZMAFile(io.BytesIO(raw)):
            m=HEAD.search(line)
            if not m:continue
            k=tuple(map(tuple,json.loads(m[1]))),int(m[2])
            if k not in W:continue
            q=json.loads(line);h,j=key(q);mode=q.get('status')
            if k!=(h,j):raise ValueError('metadata and decoded head disagree')
            if mode not in ('closed','binomial','mixed_quotient','mantissa_quotient'):continue
            if mode=='closed':
                p=q.get('profile','relaxed')
                if p not in ('relaxed','ordered','colored'):continue
                proof=q['proof'];nodes=q['nodes'];label='cross-scalar'
            else:p=mode;proof=[[],'quotient'];nodes=1;label='cross-quotient'
            for g,exchange in W[h,j]:
                old=records.get((g,j))
                if old and old['nodes']<=nodes:continue
                r=dict(head=g,first=j,multiplicity=I[g,j],status='closed',profile=label,
                       exchange=exchange,source_head=h,source_profile=p,proof=proof,nodes=nodes)
                if label=='cross-quotient':r['source_cap']=q['cap']
                records[g,j]=r;kept+=1
        local_found+=1
        print(str(path.relative_to(ROOT)),kept,len(records),flush=True)
    B=[(0,[],i) for i in range(8)]
    for q in sorted(records.values(),key=lambda z:-z['nodes']):
        w,l,i=min(B,key=lambda s:s[0]);l.append(q);B[i]=w+q['nodes'],l,i
    for _,l,i in B:
        with lzma.open(WORK/f'legacy-{i:02}.xz','wt',preset=3) as f:
            for q in l:f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(archives=local_found,heads=len(records),configurations=sum(I[k] for k in records)),flush=True)
