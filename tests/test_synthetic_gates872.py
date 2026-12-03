from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Observation872
from test_synthetic_gates871 import fixture_plan871
from test_synthetic_temporal809 import day


def observation872(index=0, actual=b"expected"):
    p = fixture_plan871()
    return Observation872(p.fixtures[index].digest, p.manifest.digest,
                          p.manifest.run.code_sha, actual, b"synthetic audit", day(15))


class Observation872Tests(unittest.TestCase):
    def test_content_bound_observation_not_attestation(self):
        o = observation872()
        self.assertNotEqual(o.digest, replace(o, audit_bytes=b"other audit").digest)
        self.assertNotEqual(o.digest, replace(o, actual_bytes=b"other").digest)
        for changes in ({"code_sha":"bad"},{"fixture_digest":"bad"},{"manifest_digest":"bad"},
                        {"actual_bytes":b""},{"audit_bytes":b""}):
            with self.assertRaises(ValueError):
                replace(o, **changes)
