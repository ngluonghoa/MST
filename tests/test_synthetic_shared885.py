from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import replay885
from test_synthetic_shared882 import terminals882


class Replay885Tests(unittest.TestCase):
    def test_complete_replay_and_exact_trace(self):
        r = replay885(terminals882())
        self.assertEqual(tuple(a.observation_id for a in r.allocations),("obs","obs2"))
        self.assertEqual(r.allocations[-1].remaining,(("order-0",0),("order-1",0)))
        self.assertEqual(tuple(f.shares for f in r.allocations[1].fills),(100,))
        for a in (r.allocations[:1],tuple(reversed(r.allocations)),
                  (replace(r.allocations[0],unallocated=100),r.allocations[1])):
            with self.assertRaises(ValueError):
                replace(r,allocations=a)
