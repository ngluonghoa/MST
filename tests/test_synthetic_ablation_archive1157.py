import unittest
import json
from test_synthetic_ablation_archive1155 import archive_fixture1155
from swing_trading.synthetic_ablation_archive1149 import output1157
from swing_trading.synthetic_manifest849 import Kind856


class Output1157Tests(unittest.TestCase):
    def test_evidence_without_real_performance_claim(self):
        a = archive_fixture1155()
        o = output1157(a,a.inputs.manifest.study.stop)
        self.assertEqual(dict(o.counts)[Kind856.EVENT],1)
        self.assertEqual(dict(o.counts)[Kind856.TRADE],0)
        event,audit = (json.loads(r.content) for r in o.artifacts)
        self.assertEqual(len(event["paired"]),6)
        self.assertFalse(audit["actual_detector_execution_verified"])
        self.assertFalse(audit["holdout_verified"])
