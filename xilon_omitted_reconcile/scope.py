"""Reconstruct the immutable omitted inventory and its previous proof union."""
from pathlib import Path
from types import SimpleNamespace
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'xilon_exhaustivity_live')]
from ledger_wave import recover
PRIOR=ROOT/'xilon_archive_reaudit_methods/mantissa-receipt.json'
WORK=Path(__file__).parent/'work'
PRIOR_PIN='320f43a41414e769d1667b13108feeec31e51ced9f8140c9c4c3534c2f5f4445'
PIN='9abb69f7469e95b8af6363f90acb8421a8de45cf8027c462b78fbe4f941c5931'
def sha(x):return hashlib.sha256(x).hexdigest()
def locate(work=WORK):
    H=json.loads(PRIOR.read_bytes())['all_archive_sha256']
    wanted=set(H); found={}
    for p in ROOT.glob('**/*.xz'):
        if p.stat().st_size==0:continue
        h=sha(p.read_bytes())
        if h in wanted:found[h]=p
        if wanted<=found.keys():break
    for p in ROOT.glob('**/*.xz.part-00'):
        if wanted<=found.keys():break
        prefix=p.name.removesuffix('.part-00')
        b=b''.join(x.read_bytes() for x in sorted(p.parent.glob(prefix+'.part-*')))
        h=sha(b)
        if h in wanted and h not in found:
            t=work/(h+'.xz');t.write_bytes(b);found[h]=t
    if missing:=wanted-found.keys():raise ValueError(f'No input for {sorted(missing)}')
    return [found[x] for x in H]
def setup(work=WORK):
    if sha(PRIOR.read_bytes())!=PRIOR_PIN:raise ValueError('wrong frozen predecessor receipt')
    manifest=work/'omitted.jsonl'
    if sha(manifest.read_bytes())!=PIN:raise ValueError('wrong canonical omitted manifest')
    F=locate(work)
    return recover(SimpleNamespace(manifest=manifest,prior=PRIOR,foundation=None,old=F))
if __name__=='__main__':
    from collections import Counter
    I,d,K,P,H=setup();S=I.keys()-K
    assert P['remaining']==sum(I[z] for z in S)==50772
    for n in (8,9,10,11):
        Q={z for z in S if len(z[0])==n}
        print(n,len(Q),sum(I[z] for z in Q),Counter(sum(a!=b for a,b in g) for g,_ in Q))
    with (WORK/'open.jsonl').open('w') as f:
        for g,j in sorted(S):f.write(json.dumps([g,j,I[g,j]],separators=(',',':'))+'\n')
