import unittest
from dataclasses import replace
from test_synthetic_source_archive1145 import source_archive_fixture1145
from swing_trading.synthetic_source_archive1139 import output1147,verify1148


class Verify1148Tests(unittest.TestCase):
    def test_full_replay_and_tampered_source_error(self):
        a = source_archive_fixture1145()
        o = output1147(a,a.inputs.manifest.study.stop)
        self.assertEqual(verify1148(a,o),o)
        bad = replace(o,artifacts=(replace(o.artifacts[0],content=b"altered"),)+o.artifacts[1:])
        with self.assertRaisesRegex(ValueError,"REBUILT_SOURCE_FAULT_ARCHIVE"):
            verify1148(a,bad)
