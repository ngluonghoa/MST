from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_budget899 import trace906
from test_synthetic_shared_budget899 import budget899


class Trace906Tests(unittest.TestCase):
    def test_recompute_complete_state_trace(self):
        t = trace906(budget899())
        self.assertTrue(all(a.at<=b.at for a,b in zip(t.states,t.states[1:])))
        with self.assertRaises(ValueError):
            replace(t,states=t.states[:-1])
        with self.assertRaises(ValueError):
            replace(t,states=tuple(reversed(t.states)))
