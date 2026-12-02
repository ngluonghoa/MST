from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_portfolio_actions689 import Entitlement692, remaining_holdings690
from swing_trading.synthetic_portfolio_sales679 import initial_liquidation685
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_actions689 import action689


def dividend692(**changes):
    return action689(action_id="dividend", split_ratio=None, cash_per_share=Fraction(1,2), **changes)


class Entitlement692Tests(unittest.TestCase):
    def test_cash_entitlement_uses_exact_quantity_units(self):
        h, = remaining_holdings690(initial_liquidation685(partial676()))
        a = dividend692()
        e = Entitlement692(a,h)
        self.assertEqual(e.amount, 50*h.unit_multiplier)
        for bad in (action689(), replace(a,instrument_id="other"), None):
            with self.assertRaises(ValueError):
                Entitlement692(bad,h)
        with self.assertRaises(ValueError):
            Entitlement692(a,None)
