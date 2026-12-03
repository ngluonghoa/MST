from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_ablation839 import Mode840,Observation842,Scan841,Trial842
from test_synthetic_temporal809 import day


def trial842(mode=Mode840.A_M30,key="a",alert=True):
    frame = 30 if mode is Mode840.A_M30 else 15
    return Trial842(mode,key,"snapshot",Observation842.COMPLETE,(Scan841(frame,day(2)),),
                    day(2) if alert else None,3,20,Fraction(1) if alert else None)


class Trial842Tests(unittest.TestCase):
    def test_missing_outcomes_not_zero(self):
        t = trial842()
        self.assertIsNone(trial842(alert=False).net_r)
        for changes in ({"requests":-1},{"elapsed_ms":True},{"net_r":1},
                        {"state":Observation842.INCOMPLETE},{"first_alert":None},
                        {"source_snapshot":""}):
            with self.assertRaises(ValueError):
                replace(t,**changes)
