import unittest
from fractions import Fraction
from test_synthetic_shared_sale909 import buys909
from swing_trading.synthetic_constrained_roundtrip959 import buy_cutoffs959, buy_holdings961, balance960


class BuyHoldings961Tests(unittest.TestCase):
    def test_future_acquisitions_excluded_and_cost_conserved(self):
        t = buys909()
        times = buy_cutoffs959(t)
        self.assertEqual(sum(x.shares for x in buy_holdings961(t, times[0])), 300)
        for at in times:
            h = buy_holdings961(t, at)
            b = balance960(t, at)
            self.assertEqual(sum(x.shares for x in h), b.acquired)
            self.assertEqual(sum((x.cost for x in h), Fraction(0)), b.acquisition_cost)
        self.assertEqual(sum(x.shares for x in buy_holdings961(t, times[-1])), 600)
