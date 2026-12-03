import unittest
from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976
from swing_trading.synthetic_multi_roundtrip999 import holdings1001,marks1002
from swing_trading.synthetic_portfolio_actions689 import Mark695


def marks_at1002(t,at,price=Fraction(10)):
    return tuple(Mark695(h.instrument_id,h.venue,at.isoformat(),price,at,at)
                 for h in holdings1001(t,at))


class MultiBuyMarks1002Tests(unittest.TestCase):
    def test_exact_coverage_freshness_and_no_orphan(self):
        t = trace976(multi969())
        at = t.plan.config.frozen_utc
        m = marks_at1002(t,at)
        self.assertEqual(len(marks1002(t,at,m,0)),2)
        for bad in ((),m[:1],m+m,(replace(m[0],known_utc=at+timedelta(seconds=1)),m[1])):
            with self.assertRaises(ValueError):
                marks1002(t,at,bad,0)
