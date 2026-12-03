from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sessions889 import Study892
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_shared_sessions891 import orders891
from test_synthetic_execution659 import T


def study892():
    return Study892(orders891(),())


class Study892Tests(unittest.TestCase):
    def test_exact_global_terminal_clock(self):
        s = study892()
        t = Terminal666("order-0",Lifecycle666.CANCELLED,T,T,"fixture")
        self.assertEqual(replace(s,terminals=(t,)).terminals,(t,))
        for terms in ((t,t),(replace(t,order_id="foreign"),),
                      (replace(t,known_utc=T+timedelta(seconds=1)),)):
            with self.assertRaises(ValueError):
                replace(s,terminals=terms)
