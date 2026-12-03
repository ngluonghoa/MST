import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_constrained_cash930 import cash930
from swing_trading.synthetic_constrained_mark949 import cutoffs949, inventory950, marks951
from swing_trading.synthetic_portfolio_actions689 import Mark695


def marks_at951(e, at, price=Fraction(10)):
    return tuple(Mark695(h.instrument_id, h.venue, at.isoformat(), price, at, at)
                 for h in inventory950(e, at))


class Marks951Tests(unittest.TestCase):
    def test_exact_causal_mark_inventory(self):
        e = cash930()
        at = cutoffs949(e)[0]
        good = marks_at951(e, at)
        self.assertEqual(len(marks951(e, at, good, 0)), len(good))
        m = good[0]
        invalid = ((), good + (m,), (replace(m, instrument_id="FOREIGN"),),
                   (replace(m, known_utc=at + timedelta(seconds=1)),),
                   (replace(m, event_utc=at - timedelta(seconds=1)),))
        for marks in invalid:
            with self.assertRaises(ValueError):
                marks951(e, at, marks, 0)
        with self.assertRaises(ValueError):
            marks951(e, e.cutoff, (), -1)
        with self.assertRaises(ValueError):
            marks951(e, e.cutoff, good, 31622400)
        self.assertEqual(marks951(e, e.cutoff, (), 0), {})
