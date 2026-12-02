from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import ConcurrentBuy759,order_events762
from swing_trading.synthetic_multisession729 import multi_session735
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from swing_trading.synthetic_timeline719 import Reserve719,Buy720,Release721
from test_synthetic_concurrent759 import buy759


class Events762Tests(unittest.TestCase):
    def test_exact_reserve_fills_and_terminal_release(self):
        b = buy759()
        self.assertEqual(tuple(type(e) for e in order_events762(b)),(Reserve719,Buy720,Buy720))
        s = b.result.schedule
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff,s.cutoff,"fixture")
        events = order_events762(ConcurrentBuy759(b.risk,multi_session735(s,t)))
        self.assertEqual(tuple(type(e) for e in events),(Reserve719,Buy720,Release721))
        self.assertEqual(events[-1].terminal,t)
        s2 = replace(s,cutoff=s.order.expires_utc,sessions=())
        exp = order_events762(ConcurrentBuy759(b.risk,multi_session735(s2)))
        self.assertEqual(exp[-1].cutoff,s.order.expires_utc)
        self.assertIsNone(exp[-1].terminal)
        with self.assertRaises(ValueError):
            order_events762(None)
