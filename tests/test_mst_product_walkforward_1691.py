from dataclasses import replace
import unittest
from scripts import mst_product_walkforward1684 as p
from test_mst_product_walkforward_1690 import development
from test_source_quality import m

def locked():
    s,study,trials=development()
    r=p.run_development(s,study,trials,m5_armed=False)
    lock=p.lock_holdout(s,r,chosen_trial_id="trial-two",final_trial_id="final-1",frozen_at=m(62))
    return s,r,lock

class HoldoutLockTests(unittest.TestCase):
    def test_explicit_selection_no_tuning(self):
        s,r,lock=locked()
        self.assertEqual(lock.final_trial.profile,r.folds[1].trial.profile)
        self.assertEqual(lock.development_sha256,p.development_digest(r))
        with self.assertRaises(p.WalkForwardDenied):
            p.lock_holdout(s,r,chosen_trial_id="missing",final_trial_id="final",frozen_at=m(62))
        with self.assertRaises(p.WalkForwardDenied):
            p.lock_holdout(s,r,chosen_trial_id="trial-one",final_trial_id="trial-two",frozen_at=m(62))
