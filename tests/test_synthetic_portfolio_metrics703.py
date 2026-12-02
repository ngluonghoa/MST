import unittest
from fractions import Fraction
from swing_trading.synthetic_portfolio_metrics699 import outcome_quality703, closed_lots701
from test_synthetic_portfolio_metrics699 import scope699


class Quality703Tests(unittest.TestCase):
    def test_expectancy_and_undefined_profit_factor(self):
        s = scope699()
        r = outcome_quality703(s)
        lot, = closed_lots701(s)
        self.assertEqual(r.expectancy_net_r,lot.net_r)
        self.assertEqual(r.gross_positive_net_pnl,max(lot.net_pnl,Fraction(0)))
        self.assertEqual(r.gross_negative_net_pnl_magnitude,max(-lot.net_pnl,Fraction(0)))
        self.assertEqual(r.profit_factor, Fraction(0) if lot.net_pnl<0 else None)
        empty = outcome_quality703(scope699(False))
        self.assertIsNone(empty.expectancy_net_r)
        self.assertIsNone(empty.profit_factor)
