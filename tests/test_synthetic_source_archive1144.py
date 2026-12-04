import unittest
from dataclasses import replace
from datetime import timedelta
from test_synthetic_source_archive1141 import plan_fixture1141
from swing_trading.synthetic_source_archive1139 import Fault1139,inventory1141,endpoint_counts1144
from swing_trading.source_capability_evidence import ProbeEndpoint


class EndpointCounts1144Tests(unittest.TestCase):
    def test_denominators_not_pooled(self):
        p = plan_fixture1141()
        dnse = replace(p.attempts[-1],probe_id="dnse",endpoint=ProbeEndpoint.DNSE_DAY,
                       fault=Fault1139.EMPTY,checked_at=p.attempts[-1].checked_at+timedelta(seconds=1))
        rows = endpoint_counts1144(inventory1141(replace(p,attempts=p.attempts+(dnse,))))
        self.assertEqual({r.endpoint:r.counts.attempts for r in rows},{p.attempts[0].endpoint:4,ProbeEndpoint.DNSE_DAY:1})
