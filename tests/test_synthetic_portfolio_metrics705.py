import unittest
from fractions import Fraction
from swing_trading.synthetic_portfolio_metrics699 import turnover705
from test_synthetic_portfolio_metrics699 import scope699


class Turnover705Tests(unittest.TestCase):
    def test_gross_notional_not_net_cash(self):
        s = scope699()
        a = turnover705(s)
        buy = s.state.base.lots[0].proof.fill
        sell = s.state.sales[0].proof.fill
        self.assertEqual(a.gross_buy_notional,Fraction(buy.price)*buy.shares)
        self.assertEqual(a.gross_sell_notional,Fraction(sell.price)*sell.shares)
        self.assertEqual(a.two_sided_turnover,(a.gross_buy_notional+a.gross_sell_notional)/a.initial_capital)
        self.assertEqual(turnover705(scope699(False)).gross_sell_notional,0)
        with self.assertRaises(ValueError):
            turnover705(None)
