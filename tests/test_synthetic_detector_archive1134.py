import unittest
from dataclasses import replace
from test_detector_event642 import cohort_fixture642
from swing_trading.detector_event_validation639 import cohort642
from swing_trading.synthetic_detector_archive1129 import event_rows1134


class EventRows1134Tests(unittest.TestCase):
    def test_matched_and_missing_coverage_distinct(self):
        c = cohort_fixture642()
        rows = event_rows1134(c)
        self.assertEqual(tuple(r["status"] for r in rows),("MATCHED","MATCHED"))
        self.assertIsNone(rows[0]["first_actionable_utc"])
        bad = cohort642(c.scope,c.protocol,c.as_of,events=c.events,labels=c.labels,
                        windows=(replace(c.coverage[0],detector_complete=False),))
        self.assertEqual(tuple(r["status"] for r in event_rows1134(bad)),("UNRESOLVED","UNRESOLVED"))
