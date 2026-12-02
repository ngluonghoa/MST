from dataclasses import replace
from datetime import timedelta
from fractions import Fraction
import unittest

from swing_trading.synthetic_portfolio669 import Reservation672, initial_portfolio674
from swing_trading.contracts import Strategy
from test_synthetic_execution659 import T, D
from test_synthetic_portfolio670 import risk670
from test_synthetic_portfolio671 import config671
from test_synthetic_portfolio673 import lot673


class Snapshot674Tests(unittest.TestCase):
    def test_initial_state_and_exact_inventory_conservation(self):
        s = initial_portfolio674(config671())
        self.assertEqual((s.cash, s.available_cash, s.total_risk), (5000,5000,0))
        r = Reservation672(risk670(), 200)
        registered = replace(s, reservations=(r,), order_ids=("order",), alert_ids=("alert",))
        self.assertEqual(registered.cash_reserved, 2004)
        for changes in ({"cash": Fraction(4999)}, {"cash": Fraction(-1)}, {"cash": 5000},
                        {"config": None}, {"as_of": T-timedelta(seconds=1)},
                        {"reservations": [r]}, {"reservations": (r,)},
                        {"order_ids": ("x","x"), "alert_ids": ("a","b")},
                        {"order_ids": ("x",)}, {"lots": (None,)}):
            with self.assertRaises(ValueError):
                replace(s, **changes)
        for changes in ({"reservations": (r,r)}, {"config": replace(s.config, strategy=Strategy.SWING)},
                        {"config": replace(s.config, currency_policy="other")},
                        {"config": replace(s.config, risk_limit=Fraction(100))},
                        {"reservations": (r, Reservation672(risk670(order_id="two"), 200)),
                         "order_ids": ("order","two"), "alert_ids": ("alert","other")}):
            with self.assertRaises(ValueError):
                replace(registered, **changes)
        lot = lot673()
        held = replace(s, lots=(lot,), order_ids=("order",), alert_ids=("alert",),
                       cash=s.cash-lot.acquisition_cost)
        self.assertEqual(held.total_risk, lot.reserved_risk)
        for changes in ({"lots": (lot,lot)}, {"cash": s.cash},
                        {"reservations": (r,)}, {"reservations": (Reservation672(replace(r.risk, stop=D("9.1")),100),)}):
            with self.assertRaises(ValueError):
                replace(held, **changes)
