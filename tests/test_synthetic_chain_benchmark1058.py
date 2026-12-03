import unittest
from fractions import Fraction as F
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_chain_benchmark1049 import report1058
from swing_trading.synthetic_experiment709 import BootstrapPolicy716


class BenchmarkReport1058Tests(unittest.TestCase):
    def test_exact_self_reference_control_and_no_market_authority(self):
        s = study1050()
        r = report1058(s,BootstrapPolicy716(17,200,False))
        self.assertEqual(r.comparison.compound_delta,F(0))
        self.assertEqual(r.comparison.relative_terminal_wealth,F(1))
        self.assertEqual(r.support.ties,len(s.primary.cycles))
        self.assertEqual(r.rows[-1].primary_close,s.primary.final_cash)
        self.assertEqual(len(r.digest),64)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_benchmark_verified)
