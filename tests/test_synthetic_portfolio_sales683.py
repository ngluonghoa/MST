from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_portfolio_sales679 import CashReleaseTerms683
from test_synthetic_execution659 import T
from test_synthetic_portfolio_sales682 import sale682


def cash683():
    return CashReleaseTerms683(sale682(), "cash-fixture", 2, T)


class CashTerms683Tests(unittest.TestCase):
    def test_explicit_cash_release_terms(self):
        c = cash683()
        for changes in ({"sale": None}, {"revision": ""}, {"release_session": 0},
                        {"known_utc": T-timedelta(seconds=1)}):
            with self.assertRaises(ValueError):
                replace(c, **changes)
