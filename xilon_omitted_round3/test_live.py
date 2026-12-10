"""Small independent physical-copy-kernel regressions."""
import screen3
from copy_live import activate,edges,path,physical_cut,physical_cycle
import phase_wave

def test_kernel():
    g=((0,0),(1,1),(0,0))
    assert physical_cycle(g,[0]*3,[None]*3)
    activate()
    assert phase_wave.check(g,2,3,[[],'physical-cycle'],raw=[])['physical-cycle']==1
    try:
        phase_wave.check(((0,0),(1,0),(2,2)),2,3,[[],'physical-cycle'],raw=[])
    except ValueError:pass
    else:raise ValueError('false physical-cycle was accepted')
    g=((0,0),(1,1),(2,0))
    assert physical_cut(g,[1,1,1],[None,None,None],0,2,1,0)
    assert not physical_cut(g,[1,1,1],[None,None,None],0,2,100,0)
    print('physical geometry replay: passed')
if __name__=='__main__':test_kernel()
