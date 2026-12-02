from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import Lifecycle666, Terminal666
from swing_trading.synthetic_portfolio669 import release_order677, reserve_order675
from test_synthetic_execution659 import T
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio676 import partial676, reserved676


class Release677Tests(unittest.TestCase):
    def test_cancel_expire_and_no_rejected_partial(self):
        s, p = reserved676(), partial676()
        t = T+timedelta(seconds=1)
        c = Terminal666("order",Lifecycle666.CANCELLED,t,t,"fixture")
        a = release_order677(p,"order",t,terminal=c)
        self.assertEqual(a.cash,p.cash)
        self.assertEqual(a.cash_reserved,0)
        self.assertEqual(a.total_risk,p.lots[0].reserved_risk)
        r = replace(c,state=Lifecycle666.REJECTED)
        self.assertEqual(release_order677(s,"order",t,terminal=r).cash_reserved,0)
        expiry = s.reservations[0].risk.order.expires_utc
        self.assertEqual(release_order677(s,"order",expiry).cash_reserved,0)
        for terminal in (r, replace(c,order_id="other"), replace(c,known_utc=t+timedelta(seconds=1)),None):
            with self.assertRaises(ValueError):
                release_order677(p,"order",t,terminal=terminal)
        with self.assertRaises(ValueError):
            release_order677(s,"order",T-timedelta(seconds=1))
        with self.assertRaises(ValueError):
            release_order677(s,"missing",t,terminal=c)
        with self.assertRaises(ValueError):
            reserve_order675(a,risk670())
