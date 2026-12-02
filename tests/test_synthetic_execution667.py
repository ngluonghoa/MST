from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest

from swing_trading.synthetic_execution659 import fill_cash667
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D
from test_synthetic_execution661 import terms661
from test_synthetic_execution666 import fill666


class Costs667Tests(unittest.TestCase):
    def test_exact_side_costs_not_real_tariffs(self):
        f, v = fill666(), terms661()
        cash = fill_cash667(f, v, T)
        self.assertEqual(cash.gross, 950)
        self.assertEqual(cash.commission, Fraction(95,100))
        self.assertEqual(cash.tax, 0)
        self.assertEqual(cash.cash_delta, -Fraction(95195,100))
        sell = fill_cash667(replace(f, action=VNAction.EXIT_LONG_SELL), v, T)
        self.assertEqual(sell.tax, Fraction(95,100))
        self.assertEqual(sell.cash_delta, Fraction(94615,100))
        for changes in ({"terms_revision": "other"}, {"known_utc": T+timedelta(seconds=1)},
                        {"shares": 99}, {"price": D("9.55")}, {"action": "BUY"}):
            with self.assertRaises(ValueError):
                fill_cash667(replace(f, **changes), v, T)
        for terms in (None, replace(v, known_utc=T+timedelta(seconds=1))):
            with self.assertRaises(ValueError):
                fill_cash667(f, terms, T)
