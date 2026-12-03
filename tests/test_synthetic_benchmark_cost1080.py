import unittest
from test_synthetic_benchmark_cost1079 import replay1079
from swing_trading.synthetic_benchmark_cost1079 import buys1080
from swing_trading.synthetic_shared_sale909 import lots909


class BuyCosts1080Tests(unittest.TestCase):
    def test_exact_acquisition_inventory(self):
        replay = replay1079()
        rows = buys1080(replay)
        self.assertEqual(sum(-r.cash_delta for r in rows),
                         sum(l.cost for l in lots909(replay.plan.buys)))
        self.assertEqual(len(rows),len(lots909(replay.plan.buys)))
        self.assertTrue(all(r.tax == 0 for r in rows))
        with self.assertRaisesRegex(ValueError,"EXACT_REPLAY"):
            buys1080(None)
