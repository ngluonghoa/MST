import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import _holding1073, holding1073
from swing_trading.synthetic_portfolio_metrics699 import HoldingDuration704


class PairedHolding1073Tests(unittest.TestCase):
    def test_share_weighting_empty_support_and_unsettled_guard(self):
        a = HoldingDuration704(1,0,F(2),F(2),F(2))
        b = HoldingDuration704(3,0,F(6),F(6),F(6))
        self.assertEqual(_holding1073((a,b)).weighted_mean_seconds,F(5))
        self.assertIsNone(_holding1073(()).weighted_mean_seconds)
        with self.assertRaisesRegex(ValueError,"SETTLED_HOLDING"):
            _holding1073((HoldingDuration704(0,1,None,None,None),))
        with self.assertRaisesRegex(ValueError,"DURATION_SUPPORT"):
            _holding1073((HoldingDuration704(1,0,None,None,None),))
        self.assertEqual(holding1073(pairs1070()).mean_seconds_delta,F(0))
