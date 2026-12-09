import itertools
import json
from pathlib import Path
import random
import unittest
from arrangement import Geometry
from normalized_arrangement import Geometry as NormalizedGeometry

HERE=Path(__file__).resolve().parent


class Arrangements(unittest.TestCase):
    def test_two_reduced_steps_small_doubling_profiles(self):
        for final,rises,gclass in itertools.product(
                ((0,0),(0,1),(1,1)),itertools.product(range(2),repeat=2),
                (Geometry,NormalizedGeometry)):
            graph=gclass([(0,0),final],rises)
            for d0,d1,u0,u1,v0,v1 in itertools.product(range(3),repeat=6):
                p=[d0,d1,u0,u1,v0,v1]
                accept,w=graph.direct(p)
                if not graph.valid_copies(p):
                    self.assertFalse(accept)
                    continue
                cell=graph.cell(p)
                self.assertEqual(cell["valid"],accept)
                if accept:self.assertEqual(cell["weight"],w)

    def test_generalized_obstruction_matches_concrete_points(self):
        rng=random.Random(67)
        for gclass in (Geometry,NormalizedGeometry):
            graph=gclass([(0,0),(1,1)],[0,1])
            points=[p for p in itertools.product(range(4),repeat=6) if graph.valid_copies(p)]
            for p in points:
                region,_=graph.obstruction(p,3)
                self.assertIsNotNone(region)
                for q in rng.sample(points,min(len(points),40)):
                    if graph.contains({'inequalities':region},q):
                        valid,weight=graph.direct(q)
                        self.assertTrue(not valid or weight<3)

    def test_512_control_and_unbounded_translation(self):
        profile=json.loads((HERE/'control_profile.json').read_text())
        for gclass in (Geometry,NormalizedGeometry):
            graph=gclass(profile['parents'],profile['rises'])
            p=profile['profile']
            cell=graph.cell(p)
            self.assertEqual(graph.direct(p),(True,512))
            self.assertEqual((cell['valid'],cell['weight']),(True,512))
            self.assertEqual(graph.n-sum(graph.rises),9)
            big=p.copy();big[0]+=10**9
            for j,(a,b) in enumerate(graph.parents):
                if a==0:big[graph.n+j]+=10**9
                if b==0:big[2*graph.n+j]+=10**9
            self.assertTrue(graph.contains(cell,big))


if __name__=='__main__':
    unittest.main()
