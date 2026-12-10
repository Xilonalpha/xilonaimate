"""Generate or independently replay mixed-dominator quotient certificates."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
import lzma
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_exhaustivity_live'))
from ledger_wave import recover
from mixed_quotient import cap,checked_cap


def certificates(M,known):
    for (g,j),m in sorted(M.items()):
        if (g,j) in known:continue
        w=cap(g,j)
        if w<=1<<(len(g)-2):
            yield dict(status='mixed_quotient',head=g,first=j,multiplicity=m,cap=w)


def exact_replay(path,M,known):
    new=set()
    counts=Counter()
    families=Counter()
    with lzma.open(path,'rt') as f:
        for line in f:
            rec=json.loads(line)
            g=tuple(map(tuple,rec['head']));j=rec['first']; key=(g,j)
            if (rec['status']!='mixed_quotient' or key in known or key in new
                    or key not in M or rec['multiplicity']!=M[key]):
                raise ValueError('bad scope or duplicate head')
            w=checked_cap(g,j)
            if type(rec['cap']) is not int or rec['cap']!=w or not 0<=w<=1<<(len(g)-2):
                raise ValueError('bad bound')
            new.add(key)
            families[len(g)]+=1
            counts[len(g)]+=M[key]
    return new,families,counts


def main():
    p=ArgumentParser(description=__doc__)
    p.add_argument('manifest',type=Path);p.add_argument('prior',type=Path)
    p.add_argument('--old',type=Path,nargs='+',required=True)
    p.add_argument('--archive',type=Path)
    p.set_defaults(foundation=None)
    a=p.parse_args()
    M,digest,known,prior,_=recover(a)
    if a.archive is None:
        for r in certificates(M,known):
            print(json.dumps(r,separators=(',',':')))
        return
    new,families,counts=exact_replay(a.archive,M,known)
    P=Counter(len(g) for g,j in M.keys()-(known|new))
    print(json.dumps(dict(schema='xilon.quotient.mixed.audit.v1',manifest_sha256=digest,
        previous_receipt_sha256=hashlib.sha256(a.prior.read_bytes()).hexdigest(),
        archive_sha256=hashlib.sha256(a.archive.read_bytes()).hexdigest(),
        prior_open=prior['remaining'],newly_proved_heads=len(new),newly_proved_cases=sum(counts.values()),
        new_heads_by_length=dict(families),new_cases_by_length=dict(counts),
        remaining=prior['remaining']-sum(counts.values()),open_heads_by_length=dict(P)),
        indent=2,sort_keys=True))


if __name__=='__main__':main()
