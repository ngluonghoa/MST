from dataclasses import replace
import unittest
from scripts import mst_product_walkforward1684 as p
from test_mst_product_walkforward_1691 import locked

class HoldoutReplayTests(unittest.TestCase):
    def test_only_locked_profile_and_cutoff(self):
        s,r,lock=locked()
        final=p.run_holdout(s,r,lock,m5_armed=False)
        self.assertEqual(final.window,r.study.holdout)
        self.assertEqual(final.trial.profile,r.folds[1].trial.profile)
        self.assertFalse(final.sequence.action_eligible)
        with self.assertRaises(p.WalkForwardDenied):
            p.run_holdout(s,r,replace(lock,development_sha256="b"*64),m5_armed=False)
