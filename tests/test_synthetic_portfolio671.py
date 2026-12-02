from dataclasses import replace
from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import PortfolioConfig671
from swing_trading.contracts import Strategy
from test_synthetic_execution659 import T, D


def config671():
    return PortfolioConfig671("synthetic", Strategy.SHORT, "VND-fixture", D("1"),
                              T, Fraction(5000), Fraction(500), 2)


class Config671Tests(unittest.TestCase):
    def test_explicit_capital_risk_and_strategy_separation(self):
        p = config671()
        self.assertEqual(replace(p, strategy=Strategy.SWING).strategy, Strategy.SWING)
        for changes in ({"account_id": ""}, {"currency_policy": ""}, {"strategy": "SHORT"},
                        {"unit_multiplier": D("0")}, {"initial_cash": 5000},
                        {"risk_limit": Fraction(0)}, {"risk_limit": Fraction(6000)},
                        {"max_instruments": 0}, {"max_instruments": True}):
            with self.assertRaises(ValueError):
                replace(p, **changes)
