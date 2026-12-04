import unittest
from fractions import Fraction as F
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_benchmark_cost1079 import report1088


class CostReport1088Tests(unittest.TestCase):
    def test_exact_cost_report_and_no_real_authority(self):
        r = report1088(study1050())
        self.assertEqual(len(r.digest),64)
        self.assertEqual(r.paired.delta.net_return_delta,F(0))
        self.assertEqual(r.primary_venues,r.reference_venues)
        self.assertEqual(len(r.cycles),len(study1050().primary.cycles))
        self.assertFalse(r.real_costs_verified)
        self.assertFalse(r.historical_performance_verified)
        self.assertEqual(r.decision,"NO_TRADE")
