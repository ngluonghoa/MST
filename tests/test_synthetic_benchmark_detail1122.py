import unittest
from test_synthetic_benchmark_detail1121 import order_fixture1121
from swing_trading.synthetic_benchmark_detail1119 import nonfills1122


class NonFill1122Tests(unittest.TestCase):
    def test_actual_residuals_only(self):
        orders = order_fixture1121()
        rows = nonfills1122(orders)
        self.assertEqual(sum(r.remaining for r in rows),sum(r.state.remaining for r in orders))
        self.assertEqual(len(rows),sum(r.state.remaining>0 for r in orders))
        for r in rows:
            self.assertEqual(r.requested,r.filled+r.remaining)
            if r.reason_scope=="EXPIRED_CAUSE_NOT_ATTRIBUTED":
                self.assertIsNone(r.reason)
