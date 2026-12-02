from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_sales679 import ShareRelease679
from test_synthetic_execution659 import T
from test_synthetic_portfolio676 import partial676


def release679():
    return ShareRelease679(partial676().lots[0], "release-fixture", 1, T)


class Release679Tests(unittest.TestCase):
    def test_release_scope_and_causal_evidence(self):
        r = release679()
        self.assertEqual(r.snapshot(20, T).consumed_shares, 20)
        for changes in ({"lot": None}, {"revision": ""}, {"release_session": 0},
                        {"known_utc": T-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(r, **changes)
