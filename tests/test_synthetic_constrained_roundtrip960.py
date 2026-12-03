import unittest
from datetime import timedelta
from test_synthetic_shared_sale909 import buys909
from swing_trading.synthetic_shared_budget899 import metrics907
from swing_trading.synthetic_constrained_roundtrip959 import balance960, buy_cutoffs959


class BuyBalance960Tests(unittest.TestCase):
    def test_cash_and_reservation_are_not_double_counted(self):
        t = buys909()
        times = buy_cutoffs959(t)
        before = balance960(t, times[0])
        self.assertEqual(t.states[0].cash(t.budget.config), t.budget.config.initial_cash)
        self.assertEqual(before.acquired, 300)
        self.assertEqual(before.cash, t.budget.config.initial_cash - before.acquisition_cost)
        for state in t.states:
            r = balance960(t, state.at)
            last = next(s for s in reversed(t.states) if s.at == state.at)
            self.assertEqual(r.cash, last.cash(t.budget.config))
            self.assertEqual(r.available, r.cash - r.reserved)
        final = balance960(t, times[-1])
        expected = metrics907(t)
        self.assertEqual((final.cash, final.reserved, final.risk, final.acquired),
                         (expected.cash, expected.reserved, expected.risk, expected.acquired))
        with self.assertRaises(ValueError):
            balance960(t, times[0] - timedelta(seconds=1))
