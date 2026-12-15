import unittest
from scripts.mst_product_scanner1658 import candidate_inbox, run_d1_discovery, run_deep_review, FrameReview
from test_mst_product_scanner_1658 import scan, NOW
from test_mst_product_scanner_1659 import finding
from test_mst_product_watchlist_1656 import snapshot
class InboxTests(unittest.TestCase):
    def test_candidate_review_never_enrolls(self):
        p=run_d1_discovery(scan(),lambda s,*_:finding(s))
        d=run_deep_review(p,lambda c,t,tf:tuple(FrameReview(f,NOW,NOW,"b"*64,f=="H4") for f in tf),max_frame_requests=12)
        w=snapshot(7,[["AAA","HOSE",True]])
        inbox=candidate_inbox(p,d,w)
        self.assertEqual({r["symbol"]:r["membership"] for r in inbox["candidates"]},{"AAA":"ENABLED","BBB":"NOT_LISTED"})
        self.assertEqual(inbox["watchlist_writes"],0)
        self.assertFalse(inbox["trading_authorized"])
        self.assertEqual([s.symbol for s in w.enabled],["AAA"])
