import unittest
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_shared_budget899 import states906
from swing_trading.synthetic_multi_budget969 import events971, states972


class MultiStates972Tests(unittest.TestCase):
    def test_one_transition_per_actual_event(self):
        p = multi969()
        rows = states972(p)
        self.assertEqual(len(rows), len(events971(p)) + 1)
        self.assertEqual(rows[0].applied, (0, 0))
        for a, b in zip(rows, rows[1:]):
            self.assertEqual(sum(b.applied) - sum(a.applied), 1)
            self.assertLessEqual(a.at, b.at)
        self.assertEqual(rows[-1].balances, tuple(x for b in p.books for x in states906(b)[-1].balances))
