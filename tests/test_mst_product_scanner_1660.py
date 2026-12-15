import unittest
from scripts.mst_product_scanner1658 import run_d1_discovery, shortlist, run_deep_review, FrameReview, ScannerContractError
from test_mst_product_scanner_1658 import scan, NOW
from test_mst_product_scanner_1659 import finding
class DeepReviewTests(unittest.TestCase):
    def test_only_shortlist_and_missing_frame_abstain(self):
        x=scan(candidate_limit=1)
        p=run_d1_discovery(x,lambda s,*_:finding(s,score="9" if s.symbol=="AAA" else "2"))
        self.assertEqual(shortlist(p)[0].security.symbol,"AAA")
        calls=[]
        def evaluate(row,cutoff,frames):
            calls.append(row.security.symbol)
            return tuple(FrameReview(t,NOW,NOW,"b"*64,t=="H4") for t in frames if t!="M5")
        r=run_deep_review(p,evaluate,max_frame_requests=6)
        self.assertEqual((calls,r[0].status),(["AAA"],"ABSTAIN"))
    def test_budget_and_native_h4_denied_before_or_during_review(self):
        p=run_d1_discovery(scan(),lambda s,*_:finding(s))
        with self.assertRaises(ScannerContractError): run_deep_review(p,lambda *_:None,max_frame_requests=6)
        with self.assertRaises(ScannerContractError):
            run_deep_review(p,lambda row,t,tf:tuple(FrameReview(f,NOW,NOW,"b"*64,False) for f in tf),max_frame_requests=12)
