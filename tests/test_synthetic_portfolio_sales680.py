from dataclasses import replace
import unittest
from swing_trading.synthetic_portfolio_sales679 import SaleAllocation680
from test_synthetic_portfolio_sales679 import release679


class Allocation680Tests(unittest.TestCase):
    def test_prorated_cost_and_risk(self):
        r = release679()
        a = SaleAllocation680(r, 50)
        self.assertEqual(a.cost, r.lot.acquisition_cost/2)
        self.assertEqual(a.risk, r.lot.reserved_risk/2)
        for changes in ({"release": None}, {"shares": 0}, {"shares": 101}, {"shares": True}):
            with self.assertRaises(ValueError):
                replace(a, **changes)
