import unittest
from fractions import Fraction
from test_synthetic_ablation843 import ablation843
from swing_trading.synthetic_experiment709 import BootstrapPolicy716
from swing_trading.synthetic_ablation_archive1149 import uncertainty1154


class Uncertainty1154Tests(unittest.TestCase):
    def test_single_pair_cannot_claim_interval(self):
        a = ablation843()
        rows = uncertainty1154(a,BootstrapPolicy716(17,200,True))
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r.supported==1 and r.mean_delta==Fraction(0) and r.nominal_interval is None for r in rows))
        self.assertTrue(all(not r.iid_assumption_verified for r in rows))
