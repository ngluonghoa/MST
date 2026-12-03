from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Case869, FixturePlan871
from test_synthetic_manifest855 import input855
from test_synthetic_forward859 import plan859
from test_synthetic_forward860 import schedule860
from test_synthetic_temporal809 import day
from test_synthetic_gates870 import fixture870


def fixture_plan871():
    m = input855().manifest
    m = replace(m, protocol=replace(m.protocol, benchmarks=(plan859().baseline_id,)))
    return FixturePlan871(m, day(0), (fixture870(), fixture870(Case869.BT16)))


class FixturePlan871Tests(unittest.TestCase):
    def test_canonical_frozen_plan(self):
        p = fixture_plan871()
        a,b = p.fixtures
        self.assertNotEqual(p.digest, replace(p, fixtures=(a,)).digest)
        for changes in ({"declared_at":day(1)},{"fixtures":(a,a)},{"fixtures":(b,a)},
                        {"fixtures":()},{"fixtures":[a,b]}):
            with self.assertRaises(ValueError):
                replace(p, **changes)
