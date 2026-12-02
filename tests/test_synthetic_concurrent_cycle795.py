import unittest
from swing_trading.synthetic_concurrent_cycle789 import ConcurrentChain795
from test_synthetic_concurrent_cycle793 import cycles793


class Chain795Tests(unittest.TestCase):
    def test_chain_accepts_idle_following_cycle_not_duplicates_or_backdating(self):
        a,b = cycles793()
        c = ConcurrentChain795((a,b))
        self.assertEqual(c.initial_cash,a.evidence.trip.buy.plan.config.initial_cash)
        self.assertEqual(c.final_cash,b.settled_cash)
        for bad in ((),(None,),(a,a),(b,a),[a]):
            with self.assertRaises(ValueError):
                ConcurrentChain795(bad)
