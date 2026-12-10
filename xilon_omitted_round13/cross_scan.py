"""Find new geometries reachable from earlier checked certificates."""
import argparse,json,lzma
from pathlib import Path
from scope13 import ROOT,WORK,inputs,key,sha
from cross_modules import paths,neighbors
# Receipts authenticate previously credited archives where they are
# available. Their actual bounds will still be independently replayed.
CANDIDATES={
    1:'final-combined.xz',2:'final.xz',3:'final.xz',4:'final.xz',5:'package-final.xz',6:'package-final.xz',
    7:'final.xz',8:'final.xz',9:'final.xz',10:'final.xz',11:'final.xz',12:'final.xz',
}
def source(k):
    R=ROOT/(f'xilon_omitted_round{k}' if k!=1 else 'xilon_omitted_reconcile');r=json.loads((R/'receipt.json').read_bytes())
    p=R/'work'/CANDIDATES[k]
    if p.exists():b=p.read_bytes()
    else:b=b''.join(t.read_bytes() for t in sorted((R/'certificates').glob('verified-families.xz.part-*')))
    if sha(b)!=r['archive_sha256']:raise ValueError('historical archive differs')
    return b
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--exclude',type=Path,nargs='*',default=[]);a.add_argument('--rounds',type=int,nargs='+');a.add_argument('--prefix',default='cross');o=a.parse_args()
    I,_,_,_=inputs()
    E=set()
    for p in o.exclude:
        with lzma.open(p,'rt') as f:E.update(key(json.loads(l)) for l in f)
    W={}
    for k in (o.rounds or CANDIDATES):
        n=0
        for line in lzma.decompress(source(k)).splitlines():
            q=json.loads(line);g,j=key(q)
            if 'proof' not in q or not list(neighbors(g,j)):continue
            if (g,j) not in W or q['nodes']<W[g,j]['nodes']:W[g,j]=q
            n+=1
        print(k,n,flush=True)
    A={}
    for (g,j),m in I.items():
        if (g,j) in E:continue
        z=paths(g,j,W)
        if z is None:continue
        h,p=z;q=W[h,j]
        A[g,j]=dict(head=g,first=j,multiplicity=m,status='closed',profile='cross-module',
                    exchange=p,source_head=h,source_profile=q['profile'],proof=q['proof'],nodes=q['nodes'])
    B=[(0,[],i) for i in range(8)]
    for q in sorted(A.values(),key=lambda z:-z['nodes']):
        w,l,i=min(B,key=lambda s:s[0]);l.append(q);B[i]=w+q['nodes'],l,i
    for _,l,i in B:
        with lzma.open(WORK/f'{o.prefix}-{i:02}.xz','wt',preset=3) as f:
            for q in l:f.write(json.dumps(q,separators=(',',':'))+'\n')
    print(dict(heads=len(A),configurations=sum(I[k] for k in A)),flush=True)
