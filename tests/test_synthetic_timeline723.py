import unittest
from swing_trading.synthetic_timeline719 import Sell723, Freeze722
from swing_trading.synthetic_portfolio_sales679 import apply_sale686
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682


class Sell723Tests(unittest.TestCase):
    def test_exact_sale_and_phase(self):
        s = partial676()
        b = Freeze722(s.as_of).apply(s)
        e = Sell723(sale682())
        self.assertEqual(e.apply(b),apply_sale686(b,sale682()))
        for bad in (None,s):
            with self.assertRaises(ValueError):
                e.apply(bad)
        with self.assertRaises(ValueError):
            Sell723(None)
        with self.assertRaises(ValueError):
            e.apply(e.apply(b))
