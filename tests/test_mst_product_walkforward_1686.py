from dataclasses import replace
import unittest
from scripts import mst_product_walkforward1684 as p
from test_source_quality import m

def study():
    return p.reserve_study(tuple(m(i) for i in range(1,19)),holdout_count=2,
        train_count=3,score_count=2,horizon_seconds=60,embargo_seconds=60,expanding=False,
        inventory_revision="cutoffs-v1",universe_revision="pit-v1")

class StudyTests(unittest.TestCase):
    def test_holdout_separate_from_dev(self):
        s=study()
        self.assertEqual(s.holdout.score,(m(17),m(18)))
        self.assertLess(s.development[-1].score[-1],m(17))
        self.assertTrue(all(t not in s.holdout.score for f in s.development for t in f.train+f.score))
        with self.assertRaises(p.WalkForwardDenied):
            replace(s,holdout=replace(s.holdout,score=s.development[-1].score,
                                       train=(m(1),m(2))))
