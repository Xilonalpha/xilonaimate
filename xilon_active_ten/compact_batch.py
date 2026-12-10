"""Select the smallest closed proof for each immutable frontier path."""
import argparse
from pathlib import Path
import replay_ten as k

def small(a,b):
    # No proof assumptions are changed; selection is followed by exact replay.
    def key(t):
        p,n,_=k.round14.mosaic.tree_counts(t)
        return p,n
    return min((a,b),key=key)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument('work',type=Path);a.add_argument('out',type=Path)
    a.add_argument('--select',action='append',default=[])
    o=a.parse_args();k.round14.mosaic.join=small
    k.pack(o.work,o.out,True,o.select)
