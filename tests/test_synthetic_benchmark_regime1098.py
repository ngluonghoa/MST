import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_regime1089 import paired1089
from swing_trading.synthetic_benchmark_regime1089 import report1098
from swing_trading.synthetic_experiment709 import BootstrapPolicy716


class PairedRegimeReport1098Tests(unittest.TestCase):
    def test_immutable_no_trade_report(self):
        pair = paired1089()
        policy = BootstrapPolicy716(12,200,True)
        a = report1098(pair,policy)
        self.assertEqual(a,report1098(pair,policy))
        self.assertEqual(len(a.digest),64)
        self.assertEqual(sum(x.return_delta for x in a.pnl),F(0))
        self.assertFalse(a.market_regime_verified)
        self.assertFalse(a.historical_performance_verified)
        self.assertFalse(a.sensitivity_is_confidence_interval)
        self.assertEqual(a.decision,"NO_TRADE")
