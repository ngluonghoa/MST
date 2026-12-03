from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_shared_sessions889 import session_queue893
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_shared_sessions892 import study892
from test_synthetic_execution659 import T


class SessionQueue893Tests(unittest.TestCase):
    def test_no_future_orders_or_terminals(self):
        s = study892()
        a,b = s.orders.contenders
        later = T+timedelta(days=1)
        b = replace(b,order=replace(b.order,submitted_utc=later))
        t = Terminal666("order-1",Lifecycle666.CANCELLED,later,later,"fixture")
        s = replace(s,orders=replace(s.orders,contenders=(a,b)),terminals=(t,))
        self.assertEqual(len(session_queue893(s,0).queue.contenders),1)
        self.assertEqual(session_queue893(s,0).terminals,())
        self.assertEqual(session_queue893(s,1).terminals,(t,))
        with self.assertRaises(ValueError):
            session_queue893(s,2)
