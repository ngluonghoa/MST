import unittest
from swing_trading.synthetic_shared_budget899 import initial902
from test_synthetic_shared_budget899 import budget899


class Balance902Tests(unittest.TestCase):
    def test_empty_budget_has_no_imputed_positions(self):
        b = budget899()
        s = initial902(b)
        self.assertEqual((s.cash(b.config),s.reserved(b.risks),s.risk(b.risks)),(10000,0,0))
        self.assertEqual(tuple(x.order_id for x in s.balances),tuple(r.order.order_id for r in b.risks))
