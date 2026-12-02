from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_actions689 import DividendReceipt694, DividendState694, settle_dividend694
from test_synthetic_portfolio_actions693 import action_state693


def dividend_state694():
    return DividendState694(action_state693())


def receipt694():
    s = dividend_state694()
    t = s.as_of+timedelta(days=1)
    return DividendReceipt694(s.actions.entitlements[0],"cash-r1",t,t,t)


class Dividend694Tests(unittest.TestCase):
    def test_explicit_receipt_once(self):
        s = dividend_state694()
        r = receipt694()
        self.assertEqual(s.settled,0)
        b = settle_dividend694(s,r)
        self.assertEqual((b.pending,b.settled),(0,s.pending))
        self.assertEqual(b.as_of,r.known_utc)
        for bad in (r,None):
            with self.assertRaises(ValueError):
                settle_dividend694(b,bad)
        for changes in ({"revision":""},{"released_utc":s.as_of-timedelta(seconds=1)},
                        {"received_utc":s.as_of},{"entitlement":None}):
            with self.assertRaises(ValueError):
                replace(r,**changes)
        with self.assertRaises(ValueError):
            DividendState694(None)
        with self.assertRaises(ValueError):
            DividendState694(s.actions,[])
