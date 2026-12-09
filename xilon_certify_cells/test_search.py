"""Regression controls: prove the bound, but never exclude its equality witness."""
import unittest
from search import search, verify

class TestSearch(unittest.TestCase):
    def test_exact_bound(self):
        cert, receipt = search([[0,0],[1,1]],[0,1],3,80)
        self.assertIsNotNone(cert)
        self.assertEqual(receipt['status'], 'verified')
        self.assertTrue(verify(cert)['verified'])

    def test_sharpness_not_excluded(self):
        cert, receipt = search([[0,0],[1,1]],[0,1],2,80)
        self.assertIsNone(cert)
        self.assertEqual(receipt['status'], 'arithmetic_candidate')

    def test_budget_not_excluded(self):
        cert, receipt = search([[0,0],[1,1]],[0,1],3,1)
        self.assertIsNone(cert)
        self.assertEqual(receipt['status'], 'node_budget')

if __name__ == '__main__':
    unittest.main()
