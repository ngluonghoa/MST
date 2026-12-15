import unittest
from scripts.mst_product_pipeline1664 import analyze_watchlist,render_watchlist_reports
from test_mst_product_pipeline_1668 import args
from test_mst_product_backtest_1662 import source
class LockedReportPipelineTests(unittest.TestCase):
    def test_render_actual_private_analysis_not_detached_data(self):
        a=args();r=analyze_watchlist(**a,load_history=lambda *_:source())[0]
        pages=render_watchlist_reports(r,profile=a["profile"])
        self.assertEqual(len(pages),1)
        self.assertIn("INCOMPLETE_REPORT",pages[0].html)
        self.assertIn("NO_TRADE",pages[0].html)
    def test_hold_has_no_report(self):
        a=args();r=analyze_watchlist(**a,load_history=lambda *_:None)[0]
        self.assertEqual(render_watchlist_reports(r,profile=a["profile"]),())
