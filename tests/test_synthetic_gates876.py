from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import ForwardLink876
from test_synthetic_gates873 import registry873
from test_synthetic_forward865 import inventory865
from test_synthetic_forward867 import outcomes867
from test_synthetic_temporal809 import day


def link876():
    return ForwardLink876(registry873(), inventory865(), outcomes867())


class ForwardLink876Tests(unittest.TestCase):
    def test_exact_declared_comparator_and_cutoff(self):
        f = link876()
        self.assertEqual(f.result.paired.mean_delta, 3)
        with self.assertRaises(ValueError):
            replace(f,registry=replace(f.registry,as_of=day(19)))
        p = f.registry.plan
        foreign = replace(p,manifest=replace(p.manifest,protocol=replace(p.manifest.protocol,
                                                                       benchmarks=("other",))))
        with self.assertRaises(ValueError):
            replace(f,registry=replace(f.registry,plan=foreign,observations=()))
