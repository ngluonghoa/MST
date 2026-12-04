import unittest
from dataclasses import replace
from test_synthetic_detector_archive1131 import event_fixture1131
from swing_trading.detector_event_validation639 import cohort642
from swing_trading.synthetic_detector_archive1129 import coverage_rows1136


class CoverageRows1136Tests(unittest.TestCase):
    def test_incomplete_flags_not_provider_errors(self):
        f = event_fixture1131()
        c = f.study
        bad = cohort642(c.scope,c.protocol,c.as_of,events=c.events,labels=c.labels,
                        windows=(replace(c.coverage[0],labels_complete=False),))
        row = coverage_rows1136(replace(f,study=bad))[0]
        self.assertEqual(row["deficiencies"],("LABELS_INCOMPLETE",))
        self.assertFalse(row["provider_error_verified"])
