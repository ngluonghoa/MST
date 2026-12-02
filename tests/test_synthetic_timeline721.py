from dataclasses import replace
import unittest
from swing_trading.synthetic_timeline719 import Release721
from test_synthetic_portfolio676 import reserved676
from test_synthetic_execution659 import T


class Release721Tests(unittest.TestCase):
    def test_expiry_releases_reserved_cash_without_fill(self):
        s = reserved676()
        o = s.reservations[0].risk.order
        event = Release721(o.order_id,o.expires_utc)
        r = event.apply(s)
        self.assertEqual(r.available_cash,s.cash)
        self.assertEqual(r.lots,())
        self.assertEqual(r.as_of,o.expires_utc)
        for changes in ({"order_id":""},{"terminal":object()}):
            with self.assertRaises(ValueError):
                replace(event,**changes)
        with self.assertRaises(ValueError):
            replace(event,cutoff=T).apply(s)
        with self.assertRaises(ValueError):
            event.apply(None)
