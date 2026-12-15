from dataclasses import replace
import unittest
from scripts import mst_product_walkforward1684 as p
from test_mst_product_walkforward_1688 import example

class FoldReplayTests(unittest.TestCase):
    def test_existing_engine_exact_cutoffs(self):
        s,w,t=example()
        r=p.run_fold(s,w,t,m5_armed=False)
        self.assertEqual(tuple(f.cutoff_utc for f in r.sequence.private_frames),w.score)
        self.assertFalse(r.sequence.action_eligible)
        with self.assertRaises(p.WalkForwardDenied):
            p.run_fold(s,w,replace(t,training_digest="b"*64),m5_armed=False)
