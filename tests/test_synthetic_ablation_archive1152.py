import unittest
from dataclasses import replace
from test_synthetic_ablation843 import ablation843
from swing_trading.synthetic_ablation_archive1149 import latency1152


class Latency1152Tests(unittest.TestCase):
    def test_all_mode_joint_support(self):
        a = ablation843()
        rows = latency1152(a)
        self.assertEqual(len(rows),3)
        self.assertTrue(all(r.case_id=="a" and r.delta_seconds==0 for r in rows))
        t = replace(a.trials[0],first_alert=None,net_r=None)
        self.assertEqual(latency1152(replace(a,trials=(t,)+a.trials[1:])),())
