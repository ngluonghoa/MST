import unittest
from dataclasses import replace
from test_synthetic_execution659 import T
from swing_trading.synthetic_chain_benchmark1049 import Benchmark1049


def benchmark1049():
    return Benchmark1049("fixture-baseline-v1", "c"*64, T)


class Benchmark1049Tests(unittest.TestCase):
    def test_explicit_frozen_synthetic_reference(self):
        b = benchmark1049()
        for changes in ({"baseline_id":""},{"definition_sha256":"x"*64},{"synthetic_only":False}):
            with self.assertRaises(ValueError):
                replace(b, **changes)
