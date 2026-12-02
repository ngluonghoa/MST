from dataclasses import replace
import unittest
from swing_trading.synthetic_portfolio_sales679 import SaleRecord682, SaleAllocation680
from test_synthetic_portfolio_sales679 import release679
from test_synthetic_portfolio_sales681 import sale681


def sale682():
    r = release679()
    return SaleRecord682(sale681(), (SaleAllocation680(r, 100),), (r,))


class SaleRecord682Tests(unittest.TestCase):
    def test_conserved_allocations_and_exact_after_cost_pnl(self):
        s = sale682()
        self.assertEqual(s.cost_basis, s.allocations[0].release.lot.acquisition_cost)
        self.assertEqual(s.net_pnl, s.proceeds-s.cost_basis)
        self.assertEqual(s.risk_released, s.allocations[0].release.lot.reserved_risk)
        for changes in ({"proof": None}, {"allocations": ()}, {"allocations": (None,)},
                        {"allocations": s.allocations*2}, {"releases": ()},
                        {"allocations": (replace(s.allocations[0], shares=50),)}):
            with self.assertRaises(ValueError):
                replace(s, **changes)
