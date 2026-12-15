import unittest
from scripts.mst_product_pipeline1664 import analyze_pinned_history
from swing_trading.candidate_inventory589 import keys589
from test_unified_mode459 import profile
from test_mst_product_backtest_1662 import source
from test_source_quality import m
class ProductEngineTests(unittest.TestCase):
    def test_all_variants_still_unverified_without_approved_profile(self):
        inputs,r=analyze_pinned_history(source(),cutoff=m(30),m5_armed=False,profile=profile(()))
        self.assertEqual(tuple(x.key for x in r.private_inventory.rows),keys589())
        self.assertFalse(r.action_eligible)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertEqual(inputs.as_of_utc,m(30))
