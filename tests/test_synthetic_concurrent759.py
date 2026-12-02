from dataclasses import replace
from datetime import timedelta
import unittest
from swing_trading.synthetic_concurrent759 import ConcurrentBuy759
from swing_trading.synthetic_multisession729 import multi_session735
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_multisession730 import schedule730
from test_synthetic_portfolio670 import risk670


def buy759(other=False):
    s = schedule730()
    r = risk670()
    if other:
        r = risk670(instrument_id="OTHER",order_id="other-order",alert_id="other-alert")
        sessions = tuple(replace(e,observations=tuple(replace(q,instrument_id="OTHER",
            observation_id="other-"+q.observation_id) for q in e.observations)) for e in s.sessions)
        s = replace(s,order=r.order,sessions=sessions)
    return ConcurrentBuy759(r,multi_session735(s))


class Concurrent759Tests(unittest.TestCase):
    def test_exact_shared_risk_and_result(self):
        b = buy759()
        self.assertEqual(b.risk.order,b.result.schedule.order)
        for args in ((None,b.result),(b.risk,None),(buy759(True).risk,b.result)):
            with self.assertRaises(ValueError):
                ConcurrentBuy759(*args)
        s = b.result.schedule
        t = Terminal666(s.order.order_id,Lifecycle666.CANCELLED,s.cutoff-timedelta(seconds=1),s.cutoff,"fixture")
        with self.assertRaises(ValueError):
            ConcurrentBuy759(b.risk,multi_session735(s,t))
