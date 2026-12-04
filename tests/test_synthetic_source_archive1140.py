import unittest
from dataclasses import replace
from test_synthetic_source_archive1139 import probe_fixture1139
from swing_trading.synthetic_source_archive1139 import Fault1139,replay1140
from swing_trading.source_capability_evidence import ProbeState


class Replay1140Tests(unittest.TestCase):
    def test_distinct_observed_outcomes(self):
        p = probe_fixture1139()
        self.assertIs(replay1140(p).observation.state,ProbeState.DOWNSTREAM_UNAVAILABLE)
        self.assertIs(replay1140(replace(p,fault=Fault1139.OTHER)).observation.state,ProbeState.UNCLASSIFIED_ERROR)
        self.assertIs(replay1140(replace(p,fault=Fault1139.EMPTY)).observation.state,ProbeState.RETURNED_EMPTY)
        bad = replay1140(replace(p,fault=Fault1139.MALFORMED))
        self.assertEqual(bad.parser_failure,"FIXTURE_RESPONSE_REJECTED")
        self.assertIsNone(bad.observation)
