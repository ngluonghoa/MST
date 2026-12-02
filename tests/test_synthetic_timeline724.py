import unittest
from swing_trading.synthetic_timeline719 import Freeze722, Sell723, Settle724
from test_synthetic_portfolio676 import partial676
from test_synthetic_portfolio_sales682 import sale682
from test_synthetic_portfolio_sales684 import receipt684


class Settle724Tests(unittest.TestCase):
    def test_exact_receipt_once(self):
        b = partial676()
        s = Freeze722(b.as_of).apply(b)
        a = Sell723(sale682()).apply(s)
        e = Settle724(receipt684())
        r = e.apply(a)
        self.assertEqual(r.pending_proceeds,0)
        self.assertEqual(r.available_cash-a.available_cash,a.pending_proceeds)
        for bad in (s,b,r,None):
            with self.assertRaises(ValueError):
                e.apply(bad)
        with self.assertRaises(ValueError):
            Settle724(None)
