import copy,json,sys,unittest
from pathlib import Path
from check import transfer, polynomial
HERE=Path(__file__).parent
rows=[json.loads(line) for line in (HERE/'relabels.jsonl').read_text().splitlines()]

class Transfers(unittest.TestCase):
    def known(self,row):
        s=tuple(row['source'])
        return {s[:k]:True for k in range(2,len(s)+1)}
    def test_exact_relabelling(self):
        for row in rows:
            t=tuple(row['target'])
            self.assertEqual(transfer(row,self.known(row),{t}),t)
    def test_missing_earlier_certificate(self):
        r=rows[0];known=self.known(r);known.pop(tuple(r['source'][:2]))
        with self.assertRaises(ValueError):transfer(r,known,{tuple(r['target'])})
    def test_bad_map(self):
        r=copy.deepcopy(rows[0]);r['mapping'][0]=r['mapping'][1]
        with self.assertRaises(ValueError):transfer(r,self.known(r),{tuple(r['target'])})
    def test_nonisomorphic_target(self):
        r=copy.deepcopy(rows[0]);r['target']=list(range(len(r['target'])))
        with self.assertRaises(ValueError):transfer(r,self.known(r),{tuple(r['target'])})

if __name__=='__main__':unittest.main()
