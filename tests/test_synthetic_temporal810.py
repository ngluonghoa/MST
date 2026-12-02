from dataclasses import replace
import unittest
from swing_trading.synthetic_temporal809 import Fold809,Window809,TemporalPlan810
from test_synthetic_temporal809 import day


def plan810():
    return TemporalPlan810(Window809(Fold809.DEVELOPMENT,day(0),day(4)),
                           Window809(Fold809.VALIDATION,day(5),day(9)),
                           Window809(Fold809.HOLDOUT,day(10),day(15)),86400,day(0))


class Plan810Tests(unittest.TestCase):
    def test_explicit_gap_and_freeze(self):
        p = plan810()
        self.assertEqual(p.windows,(p.development,p.validation,p.holdout))
        for changes in ({"embargo_seconds":86401},{"embargo_seconds":True},
                        {"frozen_at":day(11)},{"validation":p.development}):
            with self.assertRaises(ValueError):
                replace(p,**changes)
