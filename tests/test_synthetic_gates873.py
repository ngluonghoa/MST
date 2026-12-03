from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Registry873
from test_synthetic_gates871 import fixture_plan871
from test_synthetic_gates872 import observation872
from test_synthetic_temporal809 import day


def registry873():
    return Registry873(fixture_plan871(), (observation872(),), day(21))


class Registry873Tests(unittest.TestCase):
    def test_foreign_duplicate_future_evidence_denied(self):
        r = registry873()
        a = r.observations[0]
        for obs in ((a,a), (replace(a, fixture_digest="0"*64),),
                    (replace(a, manifest_digest="0"*64),), (replace(a, code_sha="0"*40),),
                    (replace(a, observed_at=day(22)),)):
            with self.assertRaises(ValueError):
                replace(r, observations=obs)
        self.assertNotEqual(r.digest, replace(r, observations=()).digest)
