from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_multisession729 import resolve734
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_execution659 import T
from test_synthetic_multisession730 import schedule730


class Resolve734Tests(unittest.TestCase):
    def test_full_cancel_and_reject_before_matching(self):
        s = schedule730()
        self.assertEqual(resolve734(s)[1].state,Lifecycle666.FILLED)
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff,s.cutoff,"fixture")
        steps,state = resolve734(s,t)
        self.assertEqual((len(steps),state.filled,state.state),(1,100,Lifecycle666.CANCELLED))
        r = replace(t,state=Lifecycle666.REJECTED,event_utc=T,known_utc=T)
        self.assertEqual(resolve734(s,r)[1].state,Lifecycle666.REJECTED)
        for bad in (object(),replace(t,order_id="other"),replace(t,known_utc=s.cutoff+timedelta(seconds=1)),
                    replace(t,state=Lifecycle666.REJECTED)):
            with self.assertRaises(ValueError):
                resolve734(s,bad)
        with self.assertRaises(ValueError):
            resolve734(None)
