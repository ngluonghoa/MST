from fractions import Fraction
import unittest
from swing_trading.synthetic_experiment709 import BootstrapPolicy716
from swing_trading.synthetic_selection819 import VerifiedSelection824,paired_deltas825
from test_synthetic_selection822 import matrix822


class Paired825Tests(unittest.TestCase):
    def test_matched_delta_and_insufficient_uncertainty_sample(self):
        s = VerifiedSelection824(matrix822())
        for iid in (True,False):
            (r,) = paired_deltas825(s,BootstrapPolicy716(1,200,iid))
            self.assertEqual((r.comparator,r.count,r.mean_delta),("candidate-b",1,Fraction(2)))
            self.assertIsNone(r.nominal_interval)
            self.assertFalse(r.assumption_verified)
        with self.assertRaises(ValueError):
            paired_deltas825(s,None)
