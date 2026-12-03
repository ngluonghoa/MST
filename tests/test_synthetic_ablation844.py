from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import Observation842,quality844
from test_synthetic_ablation843 import ablation843
from test_synthetic_temporal809 import day


class Quality844Tests(unittest.TestCase):
    def test_common_denominators_and_unavailable_not_negative(self):
        a = ablation843()
        self.assertEqual((quality844(a)[0].true_alerts,quality844(a)[0].true_negatives),(1,1))
        t = replace(a.trials[0],state=Observation842.INCOMPLETE,first_alert=None,net_r=None)
        b = replace(a,trials=(t,)+a.trials[1:])
        for q in quality844(b):
            self.assertEqual((q.requested,q.comparable,q.true_alerts,q.true_negatives),(2,1,0,1))
            self.assertIsNone(q.recall)
        false = replace(a.trials[1],first_alert=day(2))
        q = quality844(replace(a,trials=(a.trials[0],false)+a.trials[2:]))[0]
        self.assertEqual(q.false_alerts,1)
