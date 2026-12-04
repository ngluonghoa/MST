import unittest
import json
from test_synthetic_source_archive1145 import source_archive_fixture1145
from swing_trading.synthetic_source_archive1139 import output1147
from swing_trading.synthetic_manifest849 import Kind856


class FaultOutput1147Tests(unittest.TestCase):
    def test_actual_synthetic_error_records_not_empty_attempts(self):
        a = source_archive_fixture1145()
        o = output1147(a,a.inputs.manifest.study.stop)
        self.assertEqual(dict(o.counts)[Kind856.SOURCE_ERROR],3)
        audit = json.loads(o.artifacts[-1].content)
        self.assertEqual(audit["counts"]["empty"],1)
        self.assertFalse(audit["live_provider_error_authenticated"])
        self.assertFalse(audit["usable_market_coverage_verified"])
        self.assertEqual(dict(o.counts)[Kind856.TRADE],0)
