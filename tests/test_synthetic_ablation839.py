from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import Opportunity839
from swing_trading.synthetic_universe829 import Instrument829
from test_synthetic_temporal809 import day


def opportunity839(key="a",target=True):
    return Opportunity839(key,Instrument829("issuer","HOSE"),day(1),day(4),day(5),target,"snapshot")


class Opportunity839Tests(unittest.TestCase):
    def test_causal_label_and_source_identity(self):
        c = opportunity839()
        self.assertTrue(c.target)
        for changes in ({"case_id":""},{"label_end":day(1)},{"label_known_at":day(3)},
                        {"target":1},{"source_snapshot":""},{"instrument":None}):
            with self.assertRaises(ValueError):
                replace(c,**changes)
