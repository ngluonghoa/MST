from dataclasses import replace
import unittest
from swing_trading.synthetic_manifest849 import Study852
from swing_trading.synthetic_universe829 import Instrument829
from test_synthetic_temporal809 import day


def study852():
    return Study852(day(0),day(15),"Asia/Ho_Chi_Minh",
                    (Instrument829("a","HOSE"),Instrument829("b","HOSE")),())


class Study852Tests(unittest.TestCase):
    def test_explicit_study_scope(self):
        s = study852()
        a,b = s.universe
        self.assertEqual(replace(s,exclusions=((a,"suspended"),)).exclusions,((a,"suspended"),))
        for changes in ({"stop":day(0)},{"timezone_id":"UTC"},{"universe":(b,a)},
                        {"universe":(a,a)},{"exclusions":((a,""),)},
                        {"exclusions":((a,"x"),(b,"y"))},
                        {"exclusions":((Instrument829("c","HOSE"),"x"),)}):
            with self.assertRaises(ValueError):
                replace(s,**changes)
