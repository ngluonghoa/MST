import unittest
from dataclasses import replace
from test_synthetic_ablation843 import ablation843
from swing_trading.synthetic_ablation839 import Observation842
from swing_trading.synthetic_ablation_archive1149 import resources1153


class Resource1153Tests(unittest.TestCase):
    def test_incomplete_attempt_cost_retained(self):
        a = ablation843()
        t = replace(a.trials[0],state=Observation842.INCOMPLETE,first_alert=None,net_r=None,requests=8)
        r = resources1153(replace(a,trials=(t,)+a.trials[1:]))[0]
        self.assertEqual((r.attempts,r.request_delta,r.incomplete_delta),(2,-5,-1))
