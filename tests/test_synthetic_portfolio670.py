from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import BuyRisk670
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D
from test_synthetic_execution660 import order660
from test_synthetic_execution661 import terms661


def risk670(**order_changes):
    o = order660()
    o = replace(o, plan=replace(o.plan, max_risk_cash=D("500")), **order_changes)
    return BuyRisk670(o, terms661(), T, "VND-fixture", D("1"), D("9"), D("11"), D("12"))


class Risk670Tests(unittest.TestCase):
    def test_exact_after_cost_model_and_causal_levels(self):
        r = risk670()
        self.assertEqual(r.cash_per_share, Fraction(1002,100))
        self.assertEqual(r.risk_per_share, Fraction(1057,1000))
        for changes in ({"order": replace(r.order, action=VNAction.EXIT_LONG_SELL)},
                        {"order": order660()}, {"terms": None}, {"terms": replace(r.terms, known_utc=T+timedelta(seconds=1))},
                        {"known_utc": T+timedelta(seconds=1)}, {"currency_policy": ""},
                        {"unit_multiplier": D("0")}, {"stop": D("0")},
                        {"stop": D("10")}, {"target2": D("10.5")},
                        {"terms": replace(r.terms, sell_fee=D("0.9"), sell_tax=D("0.2"))}):
            with self.assertRaises(ValueError):
                replace(r, **changes)
