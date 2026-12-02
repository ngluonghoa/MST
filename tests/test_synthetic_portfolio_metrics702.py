import unittest
from fractions import Fraction
from swing_trading.synthetic_portfolio_metrics699 import outcome_distribution702
from test_synthetic_portfolio_metrics699 import scope699


class Distribution702Tests(unittest.TestCase):
    def test_explicit_closed_sample_and_empty_rate(self):
        s = scope699()
        d = outcome_distribution702(s)
        p = s.state.sales[0].net_pnl
        self.assertEqual((d.wins,d.losses,d.flats),(int(p>0),int(p<0),int(p==0)))
        self.assertEqual(d.count,1)
        self.assertEqual(d.win_rate,Fraction(int(p>0)))
        self.assertIsNone(outcome_distribution702(scope699(False)).win_rate)
