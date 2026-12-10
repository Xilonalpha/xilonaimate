"""Audit the previously unresolved portion of the immutable historical removals."""
from argparse import ArgumentParser
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
from audit import checked, scan


def parse(ident):
    g,c=ident.rsplit(':',1)
    return tuple(map(tuple,json.loads(g))),(int(c)+1,11)


def audit(db,history):
    buf=history.read_bytes()
    if buf[:2]==b'\x1f\x8b': buf=gzip.decompress(buf)
    H=json.loads(buf)['records']
    with sqlite3.connect(f'{db.resolve().as_uri()}?mode=ro', uri=True) as conn:
        raw={i for i, in conn.execute('select id from configs')}
    if not H.keys()<=raw: raise ValueError('historical removal outside database')
    old=set()
    new=set()
    for ident,record in H.items():
        g,J=parse(ident)
        dom=any(p1>=p2 and q1>q2 for idx,(p2,q2) in enumerate(g) for p1,q1 in g[:idx])
        alt=all(max((q for p,q in g[:idx] if p>=pp),default=-1)<=qq for idx,(pp,qq) in enumerate(g))
        if dom==alt: raise ValueError('block order predicates differ')
        if dom or record['independent_certificate'] is not None:
            old.add(ident)
        else:
            c=checked(g,J,True)
            if c!=scan(g,J,True)[0]: raise ValueError('arithmetic predicates differ')
            if c in ('weight','phase'):new.add(ident)
    return dict(schema='xilon.history.colors.v1',original=len(H),previously_verified=len(old),
                newly_verified=len(new),remaining=len(H)-len(old|new),
                input_db_sha256=hashlib.sha256(db.read_bytes()).hexdigest(),
                input_history_unpacked_sha256=hashlib.sha256(buf).hexdigest(),
                newly_verified_ids_sha256=hashlib.sha256(('\n'.join(sorted(new))+'\n').encode()).hexdigest())


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('db',type=Path);p.add_argument('history',type=Path)
    a=p.parse_args()
    print(json.dumps(audit(a.db,a.history),indent=2,sort_keys=True))
