from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_selection819 import holdout_result828
from test_synthetic_selection827 import holdout827


class Result828Tests(unittest.TestCase):
    def test_exact_result_and_no_authority(self):
        h = holdout827()
        r = holdout_result828(h)
        self.assertEqual((r.validation.mean_net_r,r.holdout.mean_net_r,r.mean_change),(1,1,0))
        self.assertFalse(r.historical_backtest_run)
        self.assertEqual(r.decision,"NO_TRADE")
        changed = replace(h,scores=(replace(h.scores[0],net_r=Fraction(-2)),))
        b = holdout_result828(changed)
        self.assertEqual(b.mean_change,-3)
        self.assertEqual(b.frozen,r.frozen)
        self.assertNotEqual(b.evidence_digest,r.evidence_digest)
        with self.assertRaises(ValueError):
            holdout_result828(None)
