"""Reproduce the deterministic dependencies of the sharp-quarter note."""
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
SUITES=(
    ("test_replay.py",(), "regression.json"),
    ("mixed_phase.py",("--test",), "mixed_phase_regression.json"),
    ("mixed_quarter.py",("--test",), "mixed_quarter_regression.json"),
    ("half_boundary.py",("--test",), "half_boundary_regression.json"),
    ("mixed_quarter_edge.py",("--test",), "mixed_quarter_edge_regression.json"),
    ("mixed_gap_range.py",("--test",), "mixed_gap_range_regression.json"),
)


def arithmetic():
    count=0
    assert Fraction(3,2)*Fraction(9,8)*Fraction(17,16)*Fraction(33,32)<Fraction(15,8)
    for u in range(1,65):
        x=Fraction(1,1<<u)
        assert (1-x)*(1+x/2)*(1+x/4)<1-x/4
        assert (1-x)*(1+x/2)*(1+x/4)*(1+x/8)<1-x/8
        assert (1-x)*(1+x/4)*(1+x/8)<1-x/2
        count+=3
    for t in range(4,9):
        m=1<<(t-2)
        H=4*m-2
        U=sum(1<<j for j in range(0,H+1,2))
        A=U+(U<<(H-1))
        R=U<<(H-1)
        assert A.bit_length()==R.bit_length() and (A+R).bit_count()==4*m-1
        count+=1
        for g in range(1,m):
            h=m+1
            k=h+m+g+3
            U=((1<<m)-1)*(1+(1<<h))
            A=U*(1+(1<<k))
            R=U<<(k-g)
            assert A.bit_length()-R.bit_length()==g
            assert (A+R).bit_length()==A.bit_length()+1
            assert (A+R).bit_count()==4*m-1
            count+=1
    return count


def main():
    pinned=json.loads((ROOT/"quarter_note_sha256.json").read_bytes())
    for name,digest in pinned.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    for source,args,expected in SUITES:
        out=subprocess.check_output([sys.executable,str(ROOT/source),*args],cwd=ROOT.parent)
        assert out==(ROOT/expected).read_bytes(),source
    result=dict(pinned_files=len(pinned),suites=len(SUITES),independent_arithmetic_checks=arithmetic())
    print(json.dumps(result,sort_keys=True))

if __name__=="__main__":
    main()
