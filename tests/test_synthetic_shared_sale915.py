from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_sale909 import liquidation915
from test_synthetic_shared_sale911 import sale911


class Liquidation915Tests(unittest.TestCase):
    def test_exact_recomputed_sales(self):
        l = liquidation915(sale911())
        for sales in (l.sales[:-1],tuple(reversed(l.sales)),(replace(l.sales[0],proceeds=0),*l.sales[1:])):
            with self.assertRaises(ValueError):
                replace(l,sales=sales)
