from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import concurrent_sell774,sell_orders775
from swing_trading.synthetic_multisell739 import multi_sell746
from swing_trading.synthetic_execution659 import Lifecycle666
from test_synthetic_concurrent_sell771 import receipts771


class Orders775Tests(unittest.TestCase):
    def test_per_order_exact_settled_and_zero_fill(self):
        _,e = receipts771()
        rows = sell_orders775(concurrent_sell774(replace(e,receipts=e.receipts[:1])))
        self.assertEqual(sum(r.filled for r in rows),400)
        self.assertEqual(sum(r.settled for r in rows),e.receipts[0].proceeds)
        self.assertEqual(sum(r.pending for r in rows),sum(r.proceeds for r in rows)-e.receipts[0].proceeds)
        a,b = e.plan.results
        s = b.inventory.schedule
        zero = multi_sell746(replace(b.inventory,schedule=replace(s,sessions=())))
        new = replace(e,plan=replace(e.plan,results=(a,zero)),receipts=())
        rows = sell_orders775(concurrent_sell774(new))
        self.assertIn(Lifecycle666.OPEN,tuple(r.lifecycle for r in rows))
        self.assertEqual(sum(r.filled for r in rows),200)
        with self.assertRaises(ValueError):
            sell_orders775(None)
