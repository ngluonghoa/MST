import unittest
from functools import lru_cache
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_benchmark_execution1069 import paired1070


@lru_cache(maxsize=1)
def pairs1070():
    return paired1070(study1050())


class PairedExecution1070Tests(unittest.TestCase):
    def test_full_matched_cycle_inventory_and_self_control(self):
        pairs = pairs1070()
        self.assertEqual(tuple(p.index for p in pairs),(0,1))
        self.assertTrue(all(p.primary == p.reference for p in pairs))
        self.assertEqual(len(pairs),len(study1050().primary.cycles))
