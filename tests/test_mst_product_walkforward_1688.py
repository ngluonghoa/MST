import unittest
from scripts import mst_product_walkforward1684 as p
from test_mst_product_backtest_1662 import source
from test_unified_mode459 import profile
from test_source_quality import m

def example():
    w=p.FoldWindow(1,(m(20),m(30)),(m(40),m(50)),60,60)
    s=source()
    e=p.training_evidence(s,w)
    return s,w,p.freeze_trial(e,trial_id="trial-one",profile=profile(()),frozen_at=m(32))

class FrozenTrialTests(unittest.TestCase):
    def test_explicit_freeze_before_score(self):
        s,w,t=example()
        self.assertEqual(t.training_digest,p.training_evidence(s,w).digest)
        with self.assertRaises(p.WalkForwardDenied):
            p.freeze_trial(p.training_evidence(s,w),trial_id="x",profile=profile(()),frozen_at=m(40))
