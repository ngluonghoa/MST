import unittest
from test_synthetic_shared_sale909 import buys909
from swing_trading.synthetic_constrained_roundtrip959 import buy_cutoffs959


class BuyCutoffs959Tests(unittest.TestCase):
    def test_budget_and_calendar_boundary_coverage(self):
        t = buys909()
        times = buy_cutoffs959(t)
        self.assertEqual(times[0], t.budget.config.frozen_utc)
        self.assertEqual(times[-1], t.budget.replay.study.orders.calendar.cutoff)
        self.assertEqual(times, tuple(sorted(set(times))))
        self.assertTrue(all(s.at in times for s in t.states))
        self.assertTrue(all(p.cutoff in times for p in t.budget.replay.study.orders.calendar.pools))
