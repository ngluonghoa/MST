from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import initial_remaining883, eligible883
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_shared882 import terminals882
from test_synthetic_execution659 import T


class Eligibility883Tests(unittest.TestCase):
    def test_remaining_priority_and_terminal_precedence(self):
        e = terminals882()
        q = e.queue.pool.evidence.observations[0]
        r = initial_remaining883(e.queue)
        self.assertEqual(eligible883(e,q,r),("order-0","order-1"))
        t = Terminal666("order-0",Lifecycle666.CANCELLED,T,T,"fixture")
        self.assertEqual(eligible883(replace(e,terminals=(t,)),q,r),("order-1",))
        self.assertEqual(eligible883(e,q,(("order-0",0),r[1])),("order-1",))
        for remaining in ((r[0],),(("order-0",101),r[1]),tuple(reversed(r))):
            with self.assertRaises(ValueError):
                eligible883(e,q,remaining)
