from copy import deepcopy
import unittest
from scripts import mst_product_walkforward1684 as p
from test_mst_product_walkforward_1691 import locked
from test_mst_product_walkforward_1690 import development

class WalkForwardReportTests(unittest.TestCase):
    def test_separate_counts_and_reproducibility(self):
        s,r,lock=locked()
        trials=tuple(f.trial for f in r.folds)
        report=p.walkforward_report(s,r.study,trials,lock,m5_armed=False)
        self.assertEqual(len(report["development"]),2)
        self.assertEqual(report["holdout"]["scoring_frames"],1)
        self.assertFalse(report["oos_qualified"])
        self.assertFalse(report["performance_measured"])
        self.assertEqual(p.verify_walkforward_report(report,s,r.study,trials,lock,m5_armed=False),report)
        altered=deepcopy(report);altered["holdout"]["scoring_frames"]=99
        with self.assertRaises(p.WalkForwardDenied):
            p.verify_walkforward_report(altered,s,r.study,trials,lock,m5_armed=False)
