import unittest
from scripts.mst_product_pipeline1664 import replay_pinned_candidates
from test_mst_product_backtest_1662 import source
from test_validation_replay461 import schedule
from test_unified_mode459 import profile
from test_source_quality import m
class HistoricalIntegrationTests(unittest.TestCase):
    def test_replay_same_engine_without_future_verification(self):
        p=schedule((m(20),m(30)),profile(()))
        r=replay_pinned_candidates(source(),plan=p,m5_armed=False)
        self.assertIsNone(r.private_frames[0].private_preview)
        self.assertIsNotNone(r.private_frames[1].private_preview)
        self.assertFalse(r.safe_summary()["oos_qualified"])
        self.assertFalse(r.action_eligible)
