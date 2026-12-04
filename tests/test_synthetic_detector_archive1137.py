import unittest
import json
from test_synthetic_detector_archive1132 import archive_fixture1132
from test_synthetic_detector_archive1131 import lifecycle_fixture1131
from swing_trading.synthetic_detector_archive1129 import output1137
from swing_trading.synthetic_manifest849 import Kind856


class DetectorOutput1137Tests(unittest.TestCase):
    def test_actual_detector_and_phase_archives(self):
        for a in (archive_fixture1132(),archive_fixture1132(lifecycle_fixture1131())):
            o = output1137(a,a.inputs.manifest.study.stop)
            self.assertEqual(dict(o.counts)[Kind856.EVENT],1)
            self.assertEqual(dict(o.counts)[Kind856.TRADE],0)
            self.assertEqual(dict(o.counts)[Kind856.SOURCE_ERROR],0)
            audit = json.loads(o.artifacts[1].content)
            self.assertFalse(audit["provider_error_free_verified"])
            self.assertFalse(audit["historical_backtest_run"])
            self.assertEqual(audit["decision"],"NO_TRADE")
