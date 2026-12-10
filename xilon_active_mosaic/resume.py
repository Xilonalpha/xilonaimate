"""Materialize a fused proposal for another local producer pass."""
import argparse,json
from pathlib import Path
from mosaic import fuse,SUFFIXES,tree_counts
from xilon_checkpoint_core import graft

def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);z=a.parse_args()
    p=z.parent;raw=p.read_bytes()
    options=[p.with_suffix('.'+x) for x in SUFFIXES]
    options=[q for q in options if q.exists()]
    E,_,_=fuse(raw,(q.read_bytes() for q in options))
    q=json.loads(raw);R={tuple(r['path']):r for r in q['grafts']}
    for path,items in E['grafts']:
        r=R[tuple(path)]
        for cell,sub in items:graft(r['proof'],cell,sub)
    q['pending']=E['reported']
    print(json.dumps(q,separators=(',',':')))
if __name__=='__main__':main()
