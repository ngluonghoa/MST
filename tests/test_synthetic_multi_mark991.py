import unittest
from dataclasses import replace
from fractions import Fraction
from datetime import timedelta
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_portfolio_actions689 import Mark695
from swing_trading.synthetic_multi_mark989 import inventory990,marks991


def marks_at991(p,at,price=Fraction(10)):
    return tuple(Mark695(h.instrument_id,h.venue,at.isoformat(),price,at,at)
                 for h in inventory990(p,at))


class MultiMarks991Tests(unittest.TestCase):
    def test_missing_or_duplicate_future_mark_rejected(self):
        p = multi_cash979()
        at = p.buys.plan.cutoff
        marks = marks_at991(p,at)
        self.assertEqual(len(marks991(p,at,marks,0)),2)
        for bad in (marks[:1],marks+marks,(replace(marks[0],known_utc=at+timedelta(seconds=1)),marks[1])):
            with self.assertRaises(ValueError):
                marks991(p,at,bad,0)
        self.assertEqual(marks991(p,p.cutoff,(),0),{})
