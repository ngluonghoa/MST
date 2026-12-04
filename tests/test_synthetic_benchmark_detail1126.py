import unittest
import json
from test_synthetic_benchmark_detail1125 import detail_fixture1125
from swing_trading.synthetic_benchmark_detail1119 import artifacts1126
from swing_trading.synthetic_manifest849 import Kind856


class Artifacts1126Tests(unittest.TestCase):
    def test_detailed_payload_and_truthful_source_error_scope(self):
        d = detail_fixture1125()
        rows = artifacts1126(d,"a"*64)
        self.assertEqual(rows,artifacts1126(d,"a"*64))
        self.assertEqual(sum(len(json.loads(r.content)["fills"]) for r in rows if r.kind is Kind856.TRADE),len(d.fills))
        audit = json.loads(rows[0].content)
        self.assertFalse(audit["source_error_free_verified"])
        self.assertFalse(audit["detector_event_archive_verified"])
        self.assertNotIn(Kind856.SOURCE_ERROR,{r.kind for r in rows})
        with self.assertRaisesRegex(ValueError,"BOUND_DIGEST"):
            artifacts1126(d,"invalid")
