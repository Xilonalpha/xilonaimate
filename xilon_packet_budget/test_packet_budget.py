import random,sys,unittest
from pathlib import Path
from producer import packet_budget
from replay import replay
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'xilon_two_rise'))
from produce import old,packets
class PacketBudget(unittest.TestCase):
    def test_independent_implementations(self):
        rng=random.Random(651)
        for _ in range(250):
            p=[rng.randrange(i+1) for i in range(7)]
            lo=list(old.minima(p))
            hi=[lo[i]+rng.randrange(4) if rng.random()<0.5 else None for i in range(7)]
            terms=[frozenset(i for i in range(7) if m>>i&1) for m in old.poly(p)[-1]]
            self.assertEqual(packet_budget(packets(p),lo,hi,32,4),replay(p,terms,lo,hi,33,4))

if __name__=='__main__':unittest.main()
