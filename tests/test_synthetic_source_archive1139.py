import unittest
from dataclasses import replace
from datetime import datetime, timezone
from swing_trading.synthetic_source_archive1139 import Fault1139, ProbeFixture1139, payload1139
from swing_trading.source_capability_evidence import ProbeEndpoint


def probe_fixture1139():
    return ProbeFixture1139("p0","MSTFIXTURE","HOSE",ProbeEndpoint.SSI_FULL_INTRADAY,
                            datetime(2026,1,1,tzinfo=timezone.utc),Fault1139.DOWNSTREAM)


class Probe1139Tests(unittest.TestCase):
    def test_closed_fixture_only(self):
        p = probe_fixture1139()
        self.assertEqual(payload1139(p)["status"],"error")
        with self.assertRaisesRegex(ValueError,"SYNTHETIC_PROBE_SCOPE"):
            replace(p,symbol="REAL")
        with self.assertRaisesRegex(ValueError,"UNSUPPORTED_ENDPOINT_FAULT"):
            replace(p,endpoint=ProbeEndpoint.DNSE_DAY)
