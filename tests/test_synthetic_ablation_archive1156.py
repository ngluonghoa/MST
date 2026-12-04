import unittest
from dataclasses import replace
from test_synthetic_ablation_archive1155 import archive_fixture1155
from swing_trading.synthetic_ablation_archive1149 import scope1156


class Scope1156Tests(unittest.TestCase):
    def test_manifest_label_policy_and_horizon(self):
        a = archive_fixture1155()
        scope1156(a)
        m = a.inputs.manifest
        bad = replace(m,protocol=replace(m.protocol,label_horizon_seconds=1))
        with self.assertRaisesRegex(ValueError,"EXACT_LABEL_HORIZON"):
            scope1156(replace(a,inputs=replace(a.inputs,manifest=bad)))
