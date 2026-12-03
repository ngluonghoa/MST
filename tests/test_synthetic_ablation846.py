from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import Observation842,resources846
from test_synthetic_ablation843 import ablation843


class Resource846Tests(unittest.TestCase):
    def test_failures_keep_resource_costs(self):
        a = ablation843()
        for r in resources846(a):
            self.assertEqual((r.attempts,r.incomplete,r.requests,r.elapsed_ms,r.scans,r.m5_scans),
                             (2,0,6,40,2,0))
        t = replace(a.trials[0],state=Observation842.INCOMPLETE,first_alert=None,net_r=None,requests=7)
        r = resources846(replace(a,trials=(t,)+a.trials[1:]))[0]
        self.assertEqual((r.incomplete,r.requests),(1,10))
