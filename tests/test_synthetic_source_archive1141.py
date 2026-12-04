import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_source_archive1139 import probe_fixture1139
from swing_trading.synthetic_source_archive1139 import ProbePlan1141,Fault1139,inventory1141


def plan_fixture1141():
    p = probe_fixture1139()
    attempts = tuple(replace(p,probe_id=f"p{i}",checked_at=p.checked_at+timedelta(seconds=i),fault=fault)
                     for i,fault in enumerate(Fault1139))
    return ProbePlan1141(attempts,p.checked_at,p.checked_at+timedelta(minutes=1))


class Inventory1141Tests(unittest.TestCase):
    def test_exact_attempt_inventory(self):
        p = plan_fixture1141()
        self.assertEqual(tuple(r.fixture for r in inventory1141(p)),p.attempts)
        with self.assertRaisesRegex(ValueError,"CANONICAL_UNIQUE_ATTEMPTS"):
            replace(p,attempts=tuple(reversed(p.attempts)))
