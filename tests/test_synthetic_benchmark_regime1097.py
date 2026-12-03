import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_regime1090 import reports_fixture1090
from swing_trading.synthetic_benchmark_regime1089 import contributions1095, intervals1097
from swing_trading.synthetic_experiment709 import BootstrapPolicy716


class RegimeInterval1097Tests(unittest.TestCase):
    def test_full_cycle_support(self):
        rows = contributions1095(reports_fixture1090(),F(100),2)
        p = BootstrapPolicy716(12,200,True)
        a = intervals1097(rows,2,p)
        self.assertTrue(all(x.cycle_count==2 and not x.independence_verified for x in a))
        self.assertTrue(all(x.interval==(F(0),F(0)) for x in a))
        self.assertTrue(all(x.interval is None for x in intervals1097(rows,2,BootstrapPolicy716(12,200,False))))
        with self.assertRaises(ValueError):
            intervals1097(rows[:-1],2,p)
