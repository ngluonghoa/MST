from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import snapshots742
from swing_trading.synthetic_portfolio_sales679 import apply_sale686
from test_synthetic_multisell740 import inventory740
from test_synthetic_portfolio_sales682 import sale682
from test_synthetic_execution659 import T


class Snapshots742Tests(unittest.TestCase):
    def test_prior_consumption_and_exact_clock(self):
        a = inventory740()
        s = a.schedule.initial
        snap, = snapshots742(a,s,T)
        self.assertEqual(snap.consumed_shares,0)
        sold = apply_sale686(s,sale682())
        snap, = snapshots742(a,sold,T)
        self.assertEqual(snap.consumed_shares,100)
        for state,cutoff in ((None,T),(s,T-timedelta(seconds=1)),(s,a.schedule.cutoff+timedelta(seconds=1))):
            with self.assertRaises(ValueError):
                snapshots742(a,state,cutoff)
        with self.assertRaises(ValueError):
            snapshots742(None,s,T)
