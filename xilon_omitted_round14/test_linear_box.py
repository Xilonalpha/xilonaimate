"""Both a valid and a forged exact linear contradiction."""
import screen14
from linear_box import propose,check
from linear_replay import activate_linear
g=((0,0),(1,1),(2,2),(3,3))
G=[1]*4;L=[10]*4;H=[None]*4
assert propose(g,2,G,G) is None
q=propose(g,2,L,H)
assert q and check(g,2,L,H,q)
b=[q[0],[[i,c] for i,c in q[1]]];b[1][0][1]+=1
assert not check(g,2,L,H,b)
activate_linear()
t=screen14.phase_wave.check(g,2,4,[[],q],raw=[],initial_box=(L,H))
assert t['linear-box']==1
print('exact contradiction accepted, feasible box and forged certificate rejected')
