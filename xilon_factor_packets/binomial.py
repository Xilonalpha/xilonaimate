"""Replay the project's pre-existing sorted binomial proof without side effects."""
import json
from fractions import Fraction
from math import prod
from pathlib import Path

def require(test, detail):
    if not test: raise ValueError(detail)

def replay(path,max_factors=10):
    book=json.loads(Path(path).read_text())
    require(1<=max_factors<=11,'unsupported number of factors')
    all_passed=set()
    for m in range(1,max_factors+1):
        for s in range(min(m,10)):
            # For m-s so large that even all gaps 1 cannot reach the
            # required lower binade, no table is needed.
            h=1<<(m-s)
            if Fraction(3,2)**m<h:
                continue
            table=book['finite'] if s==9 else book['smaller'][str(s)]
            trie={}
            for r in table[str(m)]:
                k=tuple(r['prefix'])
                require(k not in trie,'duplicate product node')
                trie[k]=r
            seen=set()
            def visit(prefix):
                require(prefix not in seen and len(prefix)<=m,'invalid product prefix')
                seen.add(prefix)
                r=trie[prefix]
                n=prod((1+(1<<t)) for t in prefix)
                u=Fraction(n,1<<sum(prefix))
                if r['kind']=='weight':
                    require(n.bit_count()*(1<<(m-len(prefix)))<=1<<s,'bad product weight')
                elif r['kind']=='upper_level':
                    require(u>=2*h,'bad upper product binade')
                elif r['kind']=='branch':
                    d=r['cutoff'];low=prefix[-1] if prefix else 1
                    require(type(d) is int and low<=d and len(prefix)<m,
                            'bad sorted product branch')
                    require(u*(1+Fraction(1,1<<d))**(m-len(prefix))<h,
                            'product branch omits an infinite tail')
                    for t in range(low,d): visit(prefix+(t,))
                else:
                    raise ValueError('bad product leaf')
            visit(())
            require(seen==trie.keys(),'product tree has unreachable nodes')
            all_passed.add((m,s))
    return all_passed

def path_default():
    root=Path(__file__).resolve().parents[1]
    direct=root/'proof'/'binomial_certificate.json'
    return direct if direct.is_file() else root/'xilon_public'/'proof'/'binomial_certificate.json'
