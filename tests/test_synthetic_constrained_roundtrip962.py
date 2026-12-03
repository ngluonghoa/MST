import unittest
from dataclasses import replace
from fractions import Fraction
from datetime import timedelta
from test_synthetic_shared_sale909 import buys909
from swing_trading.synthetic_portfolio_actions689 import Mark695
from swing_trading.synthetic_constrained_roundtrip959 import buy_cutoffs959, buy_holdings961, buy_marks962


def buy_marks_at962(t, at, price=Fraction(10)):
    return tuple(Mark695(h.instrument_id, h.venue, at.isoformat(), price, at, at)
                 for h in buy_holdings961(t, at))


class BuyMarks962Tests(unittest.TestCase):
    def test_no_future_or_orphan_marks_and_exact_clock(self):
        t = buys909()
        start, end = buy_cutoffs959(t)[0], buy_cutoffs959(t)[-1]
        marks = buy_marks_at962(t, end)
        start_marks = buy_marks_at962(t, start)
        self.assertTrue(start_marks)
        self.assertEqual(len(buy_marks962(t, start, start_marks, 0)), len(start_marks))
        self.assertEqual(len(buy_marks962(t, end, marks, 0)), len(marks))
        for at, bad in ((start, ()), (start, marks), (end, ()), (end, marks + marks),
                        (end, (replace(marks[0], known_utc=end + timedelta(seconds=1)),))):
            with self.assertRaises(ValueError):
                buy_marks962(t, at, bad, 0)
