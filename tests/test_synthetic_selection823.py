from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_selection819 import validation_metrics823
from test_synthetic_selection822 import matrix822


class Metrics823Tests(unittest.TestCase):
    def test_exact_per_candidate_distribution(self):
        m = matrix822()
        a,b = validation_metrics823(m)
        self.assertEqual((a.mean_net_r,a.wins,a.losses,a.flats),(Fraction(1),1,0,0))
        self.assertEqual((b.mean_net_r,b.wins,b.losses,b.flats),(Fraction(-1),0,1,0))
        self.assertEqual((a.count,b.count),(1,1))
        self.assertEqual((a,b),validation_metrics823(replace(m,scores=tuple(reversed(m.scores)))))
        with self.assertRaises(ValueError):
            validation_metrics823(None)
