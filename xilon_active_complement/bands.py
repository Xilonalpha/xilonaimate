"""Focus a certified integer partition on a selected near-frontier gap."""
import argparse
from pathlib import Path
import round14
from cutbox import run
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('parent',type=Path);a.add_argument('binary',type=Path)
    a.add_argument('--nodes',type=int,default=95000);a.add_argument('--step',type=int,default=6)
    a.add_argument('--axis',type=int,default=-1)
    q=a.parse_args();run(q.parent,q.binary,q.nodes,q.step,q.axis)
