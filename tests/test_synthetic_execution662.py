from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import SessionWindow662
from test_synthetic_execution659 import T


def session662():
    return SessionWindow662("HOSE", "calendar", 1, T, T, T+timedelta(hours=4), True)


class Session662Tests(unittest.TestCase):
    def test_half_open_known_matching_window(self):
        s = session662()
        self.assertTrue(s.permits("HOSE", T, T))
        for v, event, cutoff in (("HNX", T, T), ("HOSE", T+timedelta(hours=4), T+timedelta(hours=4)),
                                 ("HOSE", T-timedelta(seconds=1), T), ("HOSE", T, T-timedelta(seconds=1))):
            self.assertFalse(s.permits(v, event, cutoff))
        self.assertFalse(replace(s, matching_allowed=False).permits("HOSE", T, T))
        self.assertFalse(replace(s, known_utc=T+timedelta(seconds=1)).permits("HOSE", T, T))
        for changes in ({"calendar_revision": ""}, {"session_index": -1},
                        {"closed_utc": T}, {"matching_allowed": None}):
            with self.assertRaises(ValueError):
                replace(s, **changes)
