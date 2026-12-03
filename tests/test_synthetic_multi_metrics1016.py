import unittest
from fractions import Fraction
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_multi_metrics1009 import rates1016


class MultiRates1016Tests(unittest.TestCase):
    def test_zero_fill_orders_and_partial_portfolio_liquidation(self):
        p = multi_cash979()
        a,b = p.books
        unsold = replace(b,replay=replay925(replace(b.replay.plan,releases=())),receipts=())
        r = rates1016(replace(p,books=(a,unsold)))
        self.assertEqual(r.buy.executed_shares,1200)
        self.assertEqual(r.sell.executed_shares,600)
        self.assertGreater(r.sell.zero_fill_orders,0)
        self.assertEqual(r.combined.share_fill_rate,Fraction(1800,r.combined.requested_shares))
