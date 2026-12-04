import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_bundle1100 import views_fixture1100
from swing_trading.synthetic_benchmark_bundle1099 import returns1101


class ReturnReconcile1101Tests(unittest.TestCase):
    def test_cycle_and_terminal_reconciliation(self):
        v = views_fixture1100()
        self.assertEqual(returns1101(v),F(0))
        with self.assertRaisesRegex(ValueError,"EXACT_CYCLE_RETURN"):
            returns1101(replace(v,marked=replace(v.marked,cycles=())))
        with self.assertRaisesRegex(ValueError,"NONEMPTY_MARKED_PATH"):
            returns1101(replace(v,marked=replace(v.marked,path=())))
        end = replace(v.marked.path[-1],active_return=F(1))
        with self.assertRaisesRegex(ValueError,"EXACT_TERMINAL_RETURN"):
            returns1101(replace(v,marked=replace(v.marked,path=v.marked.path[:-1]+(end,))))
