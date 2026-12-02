from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_actions689 import Mark695
from test_synthetic_portfolio_actions693 import action_state693


def mark695(**changes):
    s = action_state693()
    h = s.holdings[0]
    m = Mark695(h.instrument_id,h.venue,"raw-mark",Fraction(5),s.as_of,s.as_of)
    return replace(m,**changes)


class Mark695Tests(unittest.TestCase):
    def test_mark_clock_and_raw_basis(self):
        m = mark695()
        self.assertTrue(m.visible(m.known_utc,0))
        self.assertFalse(m.visible(m.known_utc+timedelta(seconds=1),0))
        self.assertFalse(m.visible(m.known_utc-timedelta(seconds=1),10))
        for changes in ({"revision":""},{"venue":"?"},{"event_utc":m.known_utc+timedelta(seconds=1)},
                        {"price":Fraction(0)},{"price":5},{"raw_post_action":False}):
            with self.assertRaises(ValueError):
                replace(m,**changes)
        for limit in (True,-1,31622401):
            with self.assertRaises(ValueError):
                m.visible(m.known_utc,limit)
