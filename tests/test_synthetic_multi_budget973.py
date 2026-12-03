import unittest
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import cash_path973, states972


class MultiCash973Tests(unittest.TestCase):
    def test_single_cash_and_oversubscribed_prefix(self):
        p = multi969()
        path = cash_path973(p)
        self.assertEqual(path[0], (p.config.initial_cash, Fraction(0)))
        self.assertEqual(path[-1][0], p.config.initial_cash - sum(b.spent for b in states972(p)[-1].balances))
        with self.assertRaisesRegex(ValueError, "MST_973_SHARED_CASH_LIMIT"):
            cash_path973(multi969(initial_cash=Fraction(10000), risk_limit=Fraction(2000)))
