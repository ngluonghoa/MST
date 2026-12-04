import unittest
from dataclasses import replace
from test_synthetic_source_archive1145 import source_archive_fixture1145
from swing_trading.synthetic_source_archive1139 import scope1146


class Scope1146Tests(unittest.TestCase):
    def test_real_provider_relabel_rejected(self):
        a = source_archive_fixture1145()
        scope1146(a)
        m = a.inputs.manifest
        wrong = replace(m,dataset=replace(m.dataset,provider_id="SSI"))
        with self.assertRaisesRegex(ValueError,"FIXTURE_PROVIDER_ONLY"):
            scope1146(replace(a,inputs=replace(a.inputs,manifest=wrong)))
