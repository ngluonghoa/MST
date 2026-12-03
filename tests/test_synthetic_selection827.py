from dataclasses import replace
import unittest
from swing_trading.synthetic_selection819 import VerifiedSelection824,freeze826,Holdout827
from test_synthetic_selection822 import matrix822
from test_synthetic_selection821 import score821
from test_synthetic_temporal809 import day
from test_synthetic_temporal811 import sample811


def holdout827():
    v = VerifiedSelection824(matrix822())
    f = freeze826(v)
    return Holdout827(v,f,(sample811("hold",10,11),),
                      (score821(v.selected,key="hold",known=11),),day(15))


class Holdout827Tests(unittest.TestCase):
    def test_exact_frozen_winner_and_causal_holdout_only(self):
        h = holdout827()
        s = h.scores[0]
        for changes in ({"frozen":replace(h.frozen,digest="0"*64)},
                        {"scores":()},
                        {"scores":(replace(s,candidate_digest=h.verified.matrix.family.candidates[1].digest),)},
                        {"scores":(replace(s,known_at=day(10)),)},
                        {"samples":(sample811("late",14,15),)},
                        {"as_of":day(14)}):
            with self.assertRaises(ValueError):
                replace(h,**changes)
