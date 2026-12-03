from dataclasses import replace
import unittest
from swing_trading.synthetic_temporal809 import Fold809,Window809,WalkPair815,WalkPlan815
from test_synthetic_temporal809 import day
from test_synthetic_temporal810 import plan810


def walk815():
    a = WalkPair815(Window809(Fold809.DEVELOPMENT,day(0),day(2)),
                    Window809(Fold809.VALIDATION,day(3),day(5)))
    b = WalkPair815(Window809(Fold809.DEVELOPMENT,day(0),day(5)),
                    Window809(Fold809.VALIDATION,day(6),day(9)))
    return WalkPlan815(plan810(),(a,b))


class Walk815Tests(unittest.TestCase):
    def test_walk_scope_and_separation(self):
        w = walk815()
        a,b = w.pairs
        self.assertEqual(len(w.pairs),2)
        for pairs in ((),(b,a),(a,a),(a,replace(b,score=replace(b.score,start=day(5)))),
                      (a,replace(b,score=replace(b.score,stop=day(11))))):
            with self.assertRaises(ValueError):
                replace(w,pairs=pairs)
