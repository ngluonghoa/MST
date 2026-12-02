from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisell739 import resolve_sell745
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_multisell744 import two_sessions744
from test_synthetic_multisell740 import inventory740


class Resolve745Tests(unittest.TestCase):
    def test_full_cancel_reject_and_partial_lifecycle(self):
        a = two_sessions744()
        s = a.schedule
        self.assertEqual(resolve_sell745(a)[1].state,Lifecycle666.FILLED)
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff,s.cutoff,"fixture")
        records,result,state = resolve_sell745(a,t)
        self.assertEqual((len(records),result.filled,result.state,state.held_shares),(1,100,Lifecycle666.CANCELLED,100))
        r = replace(t,state=Lifecycle666.REJECTED,event_utc=s.order.submitted_utc,known_utc=s.order.submitted_utc)
        self.assertEqual(resolve_sell745(a,r)[1].state,Lifecycle666.REJECTED)
        self.assertEqual(resolve_sell745(inventory740())[1].state,Lifecycle666.PARTIAL)
        for bad in (object(),replace(t,order_id="other"),replace(t,known_utc=s.cutoff+timedelta(seconds=1)),
                    replace(t,state=Lifecycle666.REJECTED)):
            with self.assertRaises(ValueError):
                resolve_sell745(a,bad)
        with self.assertRaises(ValueError):
            resolve_sell745(None)
