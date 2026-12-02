from dataclasses import replace
from datetime import timedelta
import unittest

from swing_trading.synthetic_execution659 import (
    Lifecycle666, Terminal666, reconcile_order666, simulate_fill665,
)
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661
from test_synthetic_execution662 import session662
from test_synthetic_execution663 import liquidity663


def fill666():
    return simulate_fill665(order660(), terms661(), session662(), (liquidity663(),), T,
                            remaining=200, complete_inventory=True)


class Lifecycle666Tests(unittest.TestCase):
    def test_partial_complete_cancel_reject_expiry(self):
        o, f = order660(), fill666()
        at = T+timedelta(seconds=2)
        f2 = replace(f, observation_id="next", event_utc=at, known_utc=at)
        self.assertEqual(reconcile_order666(o, (), at).state, Lifecycle666.OPEN)
        self.assertEqual(reconcile_order666(o, (f,), at).state, Lifecycle666.PARTIAL)
        self.assertEqual(reconcile_order666(o, (f,f2), at).state, Lifecycle666.FILLED)
        self.assertEqual(reconcile_order666(o, (f,), o.expires_utc).state, Lifecycle666.EXPIRED)
        c = Terminal666(o.order_id, Lifecycle666.CANCELLED, at, at, "fixture")
        self.assertEqual(reconcile_order666(o, (f,), at, terminal=c).state, Lifecycle666.CANCELLED)
        r = replace(c, state=Lifecycle666.REJECTED)
        self.assertEqual(reconcile_order666(o, (), at, terminal=r).state, Lifecycle666.REJECTED)
        for history in ((f,f), (f2,f), (replace(f, shares=300),), (None,),
                        (replace(f, instrument_id="other"),), (replace(f, shares=0),),
                        (replace(f, price=D("0")),), (replace(f, known_utc=at+timedelta(seconds=1)),)):
            with self.assertRaises(ValueError):
                reconcile_order666(o, history, at)
        for terminal in (r, replace(c, order_id="other"), replace(c, known_utc=at+timedelta(seconds=1)),
                         replace(c, event_utc=T)):
            with self.assertRaises(ValueError):
                reconcile_order666(o, (f,), at, terminal=terminal)
        with self.assertRaises(ValueError):
            reconcile_order666(o, (), T-timedelta(seconds=1))
        for changes in ({"reason": ""}, {"state": Lifecycle666.OPEN}, {"known_utc": T}):
            with self.assertRaises(ValueError):
                replace(c, **changes)
