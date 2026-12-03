from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_shared_budget899 import Budget899
from swing_trading.synthetic_portfolio669 import BuyRisk670
from swing_trading.synthetic_shared_sessions889 import replay895
from test_synthetic_shared_sessions892 import study892
from test_synthetic_execution659 import T,D,Strategy
from test_synthetic_execution661 import terms661
from test_synthetic_portfolio671 import config671


def budget899():
    s = study892()
    rows = tuple(replace(c,order=replace(c.order,plan=replace(c.order.plan,max_risk_cash=D("500"))))
                 for c in s.orders.contenders)
    s = replace(s,orders=replace(s.orders,contenders=rows))
    risks = tuple(BuyRisk670(c.order,terms661(),T,"VND-fixture",D("1"),D("9"),D("11"),D("12")) for c in rows)
    return Budget899(replay895(s),replace(config671(),initial_cash=Fraction(10000),risk_limit=Fraction(1000)),risks)


class Budget899Tests(unittest.TestCase):
    def test_exact_risk_and_portfolio_scope(self):
        b = budget899()
        for changes in ({"risks":b.risks[:1]},{"risks":tuple(reversed(b.risks))},
                        {"config":replace(b.config,strategy=Strategy.SWING)}):
            with self.assertRaises(ValueError):
                replace(b,**changes)
