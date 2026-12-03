from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Protocol853
from test_synthetic_temporal810 import plan810


def protocol853():
    return Protocol853(plan810(),("baseline",),42,86400,("fixture-only",))


class Protocol853Tests(unittest.TestCase):
    def test_explicit_seed_and_limitations(self):
        p = protocol853()
        self.assertEqual(p.seed,42)
        for changes in ({"seed":True},{"seed":-1},{"label_horizon_seconds":0},
                        {"benchmarks":()},{"benchmarks":("z","a")},
                        {"limitations":("",)},{"split":None}):
            with self.assertRaises(ValueError):
                replace(p,**changes)
