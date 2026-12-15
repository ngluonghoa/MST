import unittest
from scripts.mst_product_pipeline1664 import render_scanner_inbox,BacktestSourceDenied
class ScannerUiTests(unittest.TestCase):
    def test_separate_inbox_escapes_private_row(self):
        r={"review_only":True,"trading_authorized":False,"watchlist_writes":0,
           "candidates":[{"symbol":"<script>","venue":"HOSE","review_status":"ABSTAIN",
                          "rank_value":"1","membership":"NOT_LISTED","watchlist_change":"USER_REVIEW_REQUIRED"}]}
        html=render_scanner_inbox(r)
        self.assertIn("&lt;script&gt;",html)
        self.assertNotIn("<script>",html)
        self.assertIn("NO_TRADE",html)
        with self.assertRaises(BacktestSourceDenied):render_scanner_inbox({**r,"trading_authorized":True})
