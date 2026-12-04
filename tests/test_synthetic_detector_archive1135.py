import unittest
from test_synthetic_detector_archive1130 import phase_fixture1130
from swing_trading.synthetic_detector_archive1129 import phase_rows1135


class PhaseRows1135Tests(unittest.TestCase):
    def test_actual_distinct_phase_timelines(self):
        p = phase_fixture1130()
        rows = phase_rows1135(p)
        observations = [r for r in rows if r["kind"]=="phase_observation"]
        self.assertEqual({r["event_id"] for r in observations},{r.event_id for r in p.records})
        self.assertEqual(sum(r["kind"]=="setup_timeline" for r in rows),1)
        self.assertTrue(all(r["first_actionable_utc"] is None for r in rows))
