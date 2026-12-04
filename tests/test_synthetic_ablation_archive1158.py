import unittest
from dataclasses import replace
from test_synthetic_ablation_archive1155 import archive_fixture1155
from swing_trading.synthetic_ablation_archive1149 import output1157,verify1158


class Verify1158Tests(unittest.TestCase):
    def test_exact_rebuild_and_tampered_payload(self):
        a = archive_fixture1155()
        o = output1157(a,a.inputs.manifest.study.stop)
        self.assertEqual(verify1158(a,o),o)
        bad = replace(o,artifacts=(replace(o.artifacts[0],content=b"changed"),o.artifacts[1]))
        with self.assertRaisesRegex(ValueError,"EXACT_ABC_REBUILD"):
            verify1158(a,bad)
