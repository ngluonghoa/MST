from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_actions689 import remaining_holdings690, split_holding691
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_actions689 import action689


class Split691Tests(unittest.TestCase):
    def test_split_preserves_cost_and_rejects_fractional_shares(self):
        h, = remaining_holdings690(initial_liquidation685(partial676()))
        s = split_holding691(h, action689())
        self.assertEqual((s.shares, s.cost_basis), (200, h.cost_basis))
        for a in (action689(split_ratio=Fraction(1,3)), action689(instrument_id="other"),
                  action689(split_ratio=None,cash_per_share=Fraction(1)), None):
            with self.assertRaises(ValueError):
                split_holding691(h,a)
        with self.assertRaises(ValueError):
            split_holding691(None,action689())
