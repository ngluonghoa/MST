from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_forward859 import forward_report868
from test_synthetic_forward865 import inventory865
from test_synthetic_forward867 import outcomes867


class Report868Tests(unittest.TestCase):
    def test_separate_holdout_forward_and_no_promotion(self):
        i = inventory865()
        outcomes = outcomes867()
        r = forward_report868(i, outcomes)
        self.assertEqual((r.holdout_mean, r.observed_mean_change), (1,1))
        self.assertEqual(r.forward_digest, forward_report868(i, tuple(reversed(outcomes))).forward_digest)
        changed = forward_report868(i, (replace(outcomes[0],net_r=Fraction(4)),outcomes[1]))
        self.assertNotEqual(r.forward_digest, changed.forward_digest)
        self.assertEqual(r.holdout_digest, changed.holdout_digest)
        self.assertIsNone(forward_report868(i, ()).observed_mean_change)
        self.assertFalse(r.historical_backtest_run)
        self.assertFalse(r.forward_pass)
        self.assertFalse(r.release_approved)
        self.assertEqual(r.decision, "NO_TRADE")
