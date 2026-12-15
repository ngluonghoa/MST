import unittest
from dataclasses import replace
from datetime import timedelta
from scripts import mst_product_walkforward1684 as p
from test_mst_product_walkforward_1688 import example
from test_source_quality import m

def development():
    s,w,t=example()
    w2=p.FoldWindow(2,(m(30),m(40)),(m(60),),60,60)
    hold=p.FoldWindow(3,(m(40),m(60)),(m(80),),60,60)
    study=p.WalkForwardStudy((w,w2),hold,"calendar-1","universe-1")
    t2=p.freeze_trial(p.training_evidence(s,w2),trial_id="trial-two",profile=t.profile,frozen_at=m(42))
    return s,study,(t,t2)

class DevelopmentTests(unittest.TestCase):
    def test_all_folds_not_holdout(self):
        s,study,trials=development()
        r=p.run_development(s,study,trials,m5_armed=False)
        self.assertEqual(tuple(f.window for f in r.folds),study.development)
        with self.assertRaises(p.WalkForwardDenied):
            p.run_development(s,study,trials[:1],m5_armed=False)
        with self.assertRaises(p.WalkForwardDenied):
            p.run_development(s,study,(trials[0],replace(trials[1],trial_id=trials[0].trial_id)),m5_armed=False)
