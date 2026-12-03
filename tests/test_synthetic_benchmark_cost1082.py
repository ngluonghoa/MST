import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_cost1079 import replay1079
from swing_trading.synthetic_benchmark_cost1079 import buys1080, sells1081, totals1082, book1082


class GrossNet1082Tests(unittest.TestCase):
    def test_flat_inventory_and_gross_net_bridge(self):
        replay = replay1079()
        rows = buys1080(replay)+sells1081(replay)
        t = book1082(replay)
        self.assertEqual(t.gross_pnl-t.total_cost,t.net_pnl)
        self.assertEqual(t.net_pnl,sum(r.cash_delta for r in rows))
        self.assertEqual(totals1082(()).net_pnl,F(0))
        with self.assertRaisesRegex(ValueError,"FLAT_BOOK"):
            totals1082(buys1080(replay))
        with self.assertRaisesRegex(ValueError,"EXACT_NET_PNL"):
            totals1082((replace(rows[0],cash_delta=rows[0].cash_delta+1),)+rows[1:])
