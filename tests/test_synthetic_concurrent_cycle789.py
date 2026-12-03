from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_cycle789 import submissions789
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774
from test_synthetic_roundtrip779 import trip779


class Submissions789Tests(unittest.TestCase):
    def test_exact_submission_inventory_includes_unfilled_sell_orders(self):
        from swing_trading.synthetic_multisell739 import multi_sell746
        t = trip779()
        self.assertEqual(len(submissions789(t).orders),4)
        self.assertEqual(submissions789(t).scope.state,t.sell.final)
        p = t.sell.evidence.plan
        r = p.results[0]
        empty = replace(r.inventory,schedule=replace(r.inventory.schedule,sessions=()))
        p = replace(p,results=(multi_sell746(empty),))
        e = replace(t.sell.evidence,plan=p,receipts=())
        changed = ConcurrentRoundTrip777(t.buy,concurrent_sell774(e))
        self.assertEqual(len(submissions789(changed).orders),3)
        self.assertEqual(len(changed.sell.final.sales),0)
        with self.assertRaises(ValueError):
            submissions789(None)
