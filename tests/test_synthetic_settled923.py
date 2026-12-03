import unittest
from swing_trading.synthetic_settled919 import first_sales923
from test_synthetic_settled919 import plan919


class Sale923Tests(unittest.TestCase):
    def test_exact_fifo_allocation_and_after_cost_proceeds(self):
        rows = first_sales923(plan919())
        self.assertEqual(sum(s.fill.shares for s in rows),300)
        self.assertEqual(sum(a.shares for s in rows for a in s.allocations),300)
        self.assertTrue(all(s.proceeds>0 and s.cost>0 for s in rows))
