from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import ConcurrentBuy759,concurrent_result765,reconcile_orders766
from swing_trading.synthetic_execution659 import Lifecycle666,Terminal666
from swing_trading.synthetic_multisession729 import multi_session735
from test_synthetic_concurrent760 import plan760


class Reconcile766Tests(unittest.TestCase):
    def test_filled_cancelled_and_active_reservations(self):
        p = plan760()
        a,b = p.buys
        rows = reconcile_orders766(concurrent_result765(p))
        self.assertEqual(sum(r.filled_shares for r in rows),400)
        self.assertTrue(all(r.reserved_shares==0 for r in rows))
        s = b.result.schedule
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff,s.cutoff,"fixture")
        c = ConcurrentBuy759(b.risk,multi_session735(s,t))
        rows = reconcile_orders766(concurrent_result765(replace(p,buys=(a,c))))
        self.assertEqual(sum(r.filled_shares for r in rows),300)
        self.assertIn(Lifecycle666.CANCELLED,tuple(r.state for r in rows))
        partial = ConcurrentBuy759(b.risk,multi_session735(replace(s,sessions=s.sessions[:1])))
        rows = reconcile_orders766(concurrent_result765(replace(p,buys=(a,partial))))
        self.assertEqual(sum(r.reserved_shares for r in rows),100)
        with self.assertRaises(ValueError):
            reconcile_orders766(None)
