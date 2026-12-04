import unittest
from dataclasses import replace
from test_detector_event642 import cohort_fixture642
from test_synthetic_detector_archive1130 import phase_fixture1130
from swing_trading.synthetic_detector_archive1129 import DetectorFixture1131, fixture_bytes1131


def event_fixture1131():
    c = cohort_fixture642()
    e = c.events[0]
    return DetectorFixture1131(c,e.code_sha,e.profile_sha)


def lifecycle_fixture1131():
    p = phase_fixture1130()
    return DetectorFixture1131(p,p.plan.code_sha,p.plan.profile_sha)


class Fixture1131Tests(unittest.TestCase):
    def test_exact_fixture_and_profile(self):
        for f in (event_fixture1131(),lifecycle_fixture1131()):
            self.assertEqual(fixture_bytes1131(f),fixture_bytes1131(f))
            with self.assertRaisesRegex(ValueError,"PROFILE"):
                replace(f,profile_sha="0"*64 if f.profile_sha!="0"*64 else "1"*64)
            with self.assertRaisesRegex(ValueError,"SYNTHETIC_PROVENANCE"):
                replace(f,synthetic_only=False)
