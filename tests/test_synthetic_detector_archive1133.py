import unittest
from dataclasses import replace
from test_synthetic_detector_archive1132 import archive_fixture1132
from test_synthetic_detector_archive1131 import lifecycle_fixture1131
from swing_trading.synthetic_detector_archive1129 import protocol1133


class Protocol1133Tests(unittest.TestCase):
    def test_exact_profile_and_horizon_both_studies(self):
        for a in (archive_fixture1132(),archive_fixture1132(lifecycle_fixture1131())):
            protocol1133(a)
            m = a.inputs.manifest
            wrong = replace(m,protocol=replace(m.protocol,label_horizon_seconds=m.protocol.label_horizon_seconds+1))
            with self.assertRaisesRegex(ValueError,"EXACT_MANIFEST_PROTOCOL"):
                protocol1133(replace(a,inputs=replace(a.inputs,manifest=wrong)))
