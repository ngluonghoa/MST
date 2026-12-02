from dataclasses import replace
import unittest
from swing_trading.synthetic_cycles749 import CycleChain752
from test_synthetic_cycles750 import second750


class Chain752Tests(unittest.TestCase):
    def test_exact_sequential_reinvestment(self):
        a,b = second750()
        c = CycleChain752((a,b))
        self.assertEqual(c.initial_cash,a.timeline.config.initial_cash)
        self.assertEqual(c.final_cash,b.settled_cash)
        for cycles in ((),(a,a),(b,a),(None,),[a]):
            with self.assertRaises(ValueError):
                CycleChain752(cycles)
