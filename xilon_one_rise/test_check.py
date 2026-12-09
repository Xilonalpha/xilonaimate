import unittest
from check import verify
from produce import certificate

class Checker(unittest.TestCase):
    def cert(self,parents=(0,1,2),**kw):
        result=certificate(parents,8000,**kw)
        self.assertEqual(result['status'],'closed')
        return dict(parents=parents,**result)

    def test_complete_branch(self):
        self.assertEqual(verify(self.cert(),{})[0],(0,1,2))

    def test_corrupt_leaf_rejected(self):
        x=self.cert()
        x['tree']='no-rise'
        with self.assertRaises(ValueError):
            verify(x,{})

    def test_missing_transfer_rejected(self):
        x=self.cert(transfer=True)
        with self.assertRaises(ValueError):
            verify(x,{})
        self.assertEqual(verify(x,{(0,1):True})[0],(0,1,2))

    def test_invalid_exchange_rejected(self):
        x=self.cert()
        x['groups']=[[0,1,2]]
        with self.assertRaises(ValueError):
            verify(x,{})

if __name__=='__main__':
    unittest.main()
