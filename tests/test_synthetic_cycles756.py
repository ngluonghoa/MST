import unittest
from swing_trading.synthetic_cycles749 import CycleChain752,chain_fill756
from test_synthetic_cycles750 import second750


class Fill756Tests(unittest.TestCase):
    def test_complete_pooled_submission_denominator(self):
        r = chain_fill756(CycleChain752(second750()))
        self.assertEqual((r.submitted,r.any_fill,r.fully_filled),(4,4,4))
        self.assertEqual((r.requested_shares,r.executed_shares),(400,400))
        self.assertEqual((r.any_fill_rate,r.full_fill_rate,r.share_fill_rate),(1,1,1))
        with self.assertRaises(ValueError):
            chain_fill756(None)
