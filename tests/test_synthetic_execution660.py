from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
import unittest

from swing_trading.synthetic_execution659 import OrderIntent660
from swing_trading.vn_backtest_execution_fixture import VNAction
from test_synthetic_execution659 import T, D, SimulationPlan659, Strategy


def order660():
    return OrderIntent660(SimulationPlan659(Strategy.SHORT, "r", T, 3, D("100")),
                          "SYNTH", "HOSE", "alert", "order", VNAction.BUY,
                          T, T, T + timedelta(days=1), 200, Decimal("10"))


class Order660Tests(unittest.TestCase):
    def test_causality_identity_and_explicit_size(self):
        o = order660()
        self.assertEqual(o.alert_utc, T)
        for changes in ({"alert_id": ""}, {"venue": "OTHER"}, {"shares": 0},
                        {"action": "BUY"}, {"limit": D("0")},
                        {"submitted_utc": T - timedelta(seconds=1)},
                        {"expires_utc": T}, {"plan": None}):
            with self.assertRaises(ValueError):
                replace(o, **changes)
