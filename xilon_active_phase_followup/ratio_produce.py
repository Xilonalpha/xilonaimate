"""Produce exact continuations using the complementary-phase search binary."""
import argparse,sys
from pathlib import Path
import ratio_screen  # Sets up the frozen engine imports.
import ratio_kernel
import core_wave
def main():
    c=argparse.ArgumentParser(description=__doc__)
    for s in ('checkpoint','binary','resume_delta'):c.add_argument(s,type=Path)
    c.add_argument('--nodes',type=int,default=8000)
    a=c.parse_args()
    ratio_kernel.activate()
    # Resume in original base boxes; translate the mode without changing
    # the archived driver or any launch argument other than the producer mode.
    original=core_wave.subprocess.Popen
    def popen(args,*v,**kw):
        return original([*args[:-1],'rise-core-phase'],*v,**kw)
    core_wave.subprocess.Popen=popen
    a.affine=False
    core_wave.candidate(a)
if __name__=='__main__':main()
