"""Controls for combining coverage without double counting."""
import copy,json,unittest
from mosaic import fuse,tree_counts,join
from overlay import restrict

class MosaicTests(unittest.TestCase):
    def setUp(self):
        self.parent=dict(id='synthetic',base_record='frozen',pending=2,
                         grafts=[dict(path=[],box=[[0],[None]],
                                      proof=[[],['split',0,1,[[],'pending'],[[],'pending']]])])
    def test_combine_disjoint_closures(self):
        left=copy.deepcopy(self.parent);left['grafts'][0]['proof'][1][3]=[[],'carry']
        right=copy.deepcopy(self.parent);right['grafts'][0]['proof'][1][4]=[[],['phase-pair',2,0]]
        E,N,P=fuse(json.dumps(self.parent).encode(),map(json.dumps,(left,right)))
        self.assertEqual(E['reported'],0)
        self.assertEqual((N,P),(2,1))
        self.assertEqual(len(E['grafts'][0][1]),2)
    def test_duplicate_proposal_has_no_extra_credit(self):
        left=copy.deepcopy(self.parent);left['grafts'][0]['proof'][1][3]=[[],'carry']
        E,N,P=fuse(json.dumps(self.parent).encode(),[json.dumps(left)]*2)
        self.assertEqual((E['reported'],N,P),(1,1,0))
    def test_cannot_change_exact_parent_split(self):
        variant=copy.deepcopy(self.parent);variant['grafts'][0]['proof'][1][2]=2
        with self.assertRaises(ValueError):
            fuse(json.dumps(self.parent).encode(),[json.dumps(variant)])
    def test_nested_join_only_when_partition_matches(self):
        a=[[],['split',0,1,[[],'carry'],[[],'pending']]]
        b=[[],['split',0,1,[[],'pending'],[[],'carry']]]
        self.assertEqual(tree_counts(join(a,b)),(0,3,0))
        b[1][2]=2
        self.assertEqual(tree_counts(join(a,b)),(1,3,0))
    def test_restrict_discards_only_disjoint_children(self):
        p=[[[1,0,9,0,0]],['split',0,2,[[],'carry'],[[],'pending']]]
        self.assertEqual(restrict(p,([0],[2])),[[],'carry'])
        self.assertEqual(restrict(p,([3],[5])),[[],'pending'])
        self.assertEqual(tree_counts(restrict(p,([2],[3]))),(1,3,0))
    def test_tree_counts_distinguish_internal_leaves(self):
        self.assertEqual(tree_counts(self.parent['grafts'][0]['proof']),(2,3,0))

if __name__=='__main__':unittest.main()
