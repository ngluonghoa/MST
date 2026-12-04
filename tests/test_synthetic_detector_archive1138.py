import unittest
from dataclasses import replace
from test_synthetic_detector_archive1132 import archive_fixture1132
from swing_trading.synthetic_detector_archive1129 import output1137,verify1138


class Verify1138Tests(unittest.TestCase):
    def test_rebuild_and_reject_tampered_event_bytes(self):
        a = archive_fixture1132()
        o = output1137(a,a.inputs.manifest.study.stop)
        self.assertEqual(verify1138(a,o),o)
        bad = replace(o,artifacts=(replace(o.artifacts[0],content=b"tampered"),o.artifacts[1]))
        with self.assertRaisesRegex(ValueError,"REBUILT_DETECTOR_ARCHIVE"):
            verify1138(a,bad)
