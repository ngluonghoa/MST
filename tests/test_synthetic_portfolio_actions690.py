from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_actions689 import remaining_holdings690
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685, apply_sale686
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682


class Holdings690Tests(unittest.TestCase):
    def test_remaining_cost_is_not_sale_proceeds(self):
        base = initial_liquidation685(partial676())
        h, = remaining_holdings690(base)
        self.assertEqual(h.shares, 100)
        self.assertEqual(h.cost_basis, base.base.lots[0].acquisition_cost)
        self.assertEqual(remaining_holdings690(apply_sale686(base, sale682())), ())
        for changes in ({"lot_id": ""}, {"shares": 0}, {"venue": "?"}, {"cost_basis": 0},
                        {"cost_basis": Fraction(-1)}, {"unit_multiplier": Fraction(0)}):
            with self.assertRaises(ValueError):
                replace(h, **changes)
        with self.assertRaises(ValueError):
            remaining_holdings690(None)
