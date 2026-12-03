from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import ablation_report848
from test_synthetic_ablation843 import ablation843


class Report848Tests(unittest.TestCase):
    def test_canonical_digest_and_no_authority(self):
        a = ablation843()
        r = ablation_report848(a)
        self.assertEqual(len(r.quality),3)
        self.assertFalse(r.measured_real_performance)
        self.assertEqual(r.decision,"NO_TRADE")
        reversed_scope = replace(a,workload=replace(a.workload,cases=tuple(reversed(a.workload.cases))),
                                 trials=tuple(reversed(a.trials)))
        self.assertEqual(r,ablation_report848(reversed_scope))
        self.assertNotEqual(r.evidence_digest,ablation_report848(
            replace(a,trials=(replace(a.trials[0],requests=9),)+a.trials[1:])).evidence_digest)
        with self.assertRaises(ValueError):
            ablation_report848(None)
