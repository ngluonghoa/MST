from dataclasses import replace
import unittest
from swing_trading.synthetic_multisell739 import sale_record743
from swing_trading.synthetic_portfolio_sales679 import apply_sale686
from test_synthetic_multisell740 import inventory740


class SaleRecord743Tests(unittest.TestCase):
    def test_exact_fill_allocation_and_no_oversell(self):
        a = inventory740()
        s = a.schedule.initial
        e,f = a.schedule.sessions
        r = sale_record743(a,s,e,e.observations[0],200)
        self.assertEqual(r.proof.fill.shares,100)
        self.assertEqual(r.allocations[0].shares,100)
        self.assertEqual(r.cost_basis,s.base.lots[0].acquisition_cost)
        self.assertIsNone(sale_record743(a,apply_sale686(s,r),f,f.observations[0],100))
        with self.assertRaises(ValueError):
            sale_record743(a,s,e,replace(e.observations[0],observation_id="unknown"),200)
        with self.assertRaises(ValueError):
            sale_record743(None,s,e,e.observations[0],200)
