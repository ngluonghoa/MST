from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_selection819 import VerifiedSelection824
from test_synthetic_selection822 import matrix822


class Winner824Tests(unittest.TestCase):
    def test_winner_and_lexical_tie(self):
        m = matrix822()
        self.assertEqual(VerifiedSelection824(m).selected.candidate_id,"candidate-a")
        a,b = m.scores
        with self.assertRaises(ValueError):
            VerifiedSelection824(replace(m,scores=(a,replace(b,net_r=Fraction(2)))))
        tied = replace(m,scores=(a,replace(b,net_r=a.net_r)))
        self.assertEqual(VerifiedSelection824(tied).selected.candidate_id,"candidate-a")
        f = replace(m.family,selection=replace(m.family.selection,selected_id="candidate-b"))
        with self.assertRaises(ValueError):
            VerifiedSelection824(replace(tied,family=f))
