import unittest
from dataclasses import replace
from test_synthetic_multi_cash979 import multi_cash979
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_multi_metrics1009 import holding1014,outcomes1009


class MultiHolding1014Tests(unittest.TestCase):
    def test_quantity_weighted_duration_and_unclosed_inventory(self):
        p = multi_cash979()
        a,b = p.books
        unsold = replace(b,replay=replay925(replace(b.replay.plan,releases=())),receipts=())
        p = replace(p,books=(a,unsold))
        r = holding1014(p)
        rows = tuple(x for book in outcomes1009(p) for x in book.allocations)
        self.assertEqual((r.realized_shares,r.remaining_shares),(600,600))
        self.assertEqual(r.weighted_mean_seconds,sum(x.holding_seconds*x.shares for x in rows)/600)
