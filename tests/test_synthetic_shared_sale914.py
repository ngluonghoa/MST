from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_sale909 import sales914,lots909
from test_synthetic_shared_sale911 import sale911


class Fifo914Tests(unittest.TestCase):
    def test_global_fifo_and_no_share_reuse(self):
        s = sale911()
        rows = sales914(s)
        self.assertEqual(sum(a.shares for r in rows for a in r.allocations),600)
        self.assertEqual(rows[0].allocations[0].key,lots909(s.buys)[0].key)
        with self.assertRaises(ValueError):
            sales914(replace(s,releases=s.releases[:-1]))
