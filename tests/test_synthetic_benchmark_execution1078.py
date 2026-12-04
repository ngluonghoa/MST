import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_execution1070 import pairs1070
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_benchmark_execution1069 import report1078, effects1077, uncertainty1078
from swing_trading.synthetic_experiment709 import BootstrapPolicy716


class ExecutionReport1078Tests(unittest.TestCase):
    def test_conditional_complete_effect_support_and_immutable_report(self):
        e = effects1077(pairs1070())
        policy = BootstrapPolicy716(13,200,True)
        self.assertEqual(uncertainty1078(e,policy).interval,(F(0),F(0)))
        self.assertIsNone(uncertainty1078(e,replace(policy,assume_iid=False)).interval)
        u = uncertainty1078((replace(e[0],expectancy_delta=None),e[1]),policy)
        self.assertEqual(u.defined_count,1)
        self.assertIsNone(u.interval)
        self.assertFalse(u.independence_verified)
        r = report1078(study1050(),policy)
        self.assertEqual(r.quality.expectancy_delta,F(0))
        self.assertEqual(len(r.digest),64)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
