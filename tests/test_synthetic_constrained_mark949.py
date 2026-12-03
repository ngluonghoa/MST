import unittest
from dataclasses import replace
from test_synthetic_constrained_cash930 import cash930
from swing_trading.synthetic_constrained_cash929 import events931
from swing_trading.synthetic_constrained_mark949 import cutoffs949


class Cutoffs949Tests(unittest.TestCase):
    def test_required_causal_boundaries_and_receipt_times(self):
        e = cash930()
        times = cutoffs949(e)
        self.assertEqual(times, tuple(sorted(set(times))))
        self.assertEqual(times[0], e.replay.plan.buys.budget.replay.study.orders.calendar.cutoff)
        self.assertEqual(times[-1], e.cutoff)
        self.assertIn(e.replay.plan.sells.orders.calendar.cutoff, times)
        self.assertTrue(all(x.at in times for x in events931(e)))
        self.assertLess(len(cutoffs949(replace(e, receipts=()))), len(times))
