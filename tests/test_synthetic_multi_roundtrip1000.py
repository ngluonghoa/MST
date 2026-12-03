import unittest
from datetime import timedelta
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976,metrics977
from swing_trading.synthetic_multi_roundtrip999 import balance1000,cutoffs999


class MultiBuyBalance1000Tests(unittest.TestCase):
    def test_single_capital_at_actual_same_clock_fill(self):
        t = trace976(multi969())
        first = balance1000(t,cutoffs999(t)[0])
        self.assertEqual(first.acquired,600)
        self.assertEqual(first.cash,t.plan.config.initial_cash-first.acquisition_cost)
        final = balance1000(t,t.plan.cutoff)
        expected = metrics977(t)
        self.assertEqual((final.cash,final.reserved,final.risk,final.acquired),
                         (expected.cash,expected.reserved,expected.risk,expected.acquired))
        with self.assertRaises(ValueError):
            balance1000(t,t.plan.config.frozen_utc-timedelta(seconds=1))
