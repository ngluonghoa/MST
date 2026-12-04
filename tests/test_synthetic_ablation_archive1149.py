import unittest
from dataclasses import replace
from test_synthetic_ablation843 import ablation843
from swing_trading.synthetic_ablation839 import Observation842
from swing_trading.synthetic_ablation_archive1149 import support1149


class Support1149Tests(unittest.TestCase):
    def test_incomplete_cell_excludes_whole_case(self):
        a = ablation843()
        t = replace(a.trials[0],state=Observation842.INCOMPLETE,first_alert=None,net_r=None)
        s = support1149(replace(a,trials=(t,)+a.trials[1:]))
        self.assertFalse(s[0].comparable)
        self.assertEqual(s[0].incomplete_modes,(t.mode,))
        self.assertTrue(s[1].comparable)
