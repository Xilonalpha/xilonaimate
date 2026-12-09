import copy,json,unittest
from check import verify, replay, path_default
from pathlib import Path
from importlib.util import spec_from_file_location,module_from_spec
sp=spec_from_file_location('two_rise_producer',Path(__file__).with_name('produce.py'))
producer=module_from_spec(sp);sp.loader.exec_module(producer)
certificate=producer.certificate

class TestTwoRises(unittest.TestCase):
    def test_transport_bound(self):
        for x in range(1,128):
            for y in range(1,x+1):
                if (x+y).bit_length()<=x.bit_length():continue
                gap=x.bit_length()-y.bit_length()
                self.assertGreaterEqual(x.bit_count()+y.bit_count()-(x+y).bit_count(),gap+1)

    def test_certified_example_and_wrong_rise(self):
        p=(0,1,2,3,4,5,6,7,8,2,8)
        ident=json.dumps([(i,q) for i,q in enumerate(p)],separators=(',',':'))+':8'
        row=certificate(p,9,800,True)
        known={p[:9]:True}  # separate catalog tested by CLI replay
        self.assertEqual(row['status'],'closed')
        self.assertEqual(sum(verify(row,ident,known).values()),row['nodes'])
        bad=copy.deepcopy(row)
        bad['rise']=8
        with self.assertRaises(ValueError):verify(bad,ident,known)

    def test_original_binomial_replay_at_eleven(self):
        self.assertIn((11,9),replay(path_default(),11))

if __name__=='__main__':unittest.main()
