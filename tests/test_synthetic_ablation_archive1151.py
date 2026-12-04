import unittest
from dataclasses import replace
from test_synthetic_ablation843 import ablation843
from swing_trading.synthetic_ablation_archive1149 import discordance1151


class Discordance1151Tests(unittest.TestCase):
    def test_same_cases_not_independent_accuracy(self):
        a = ablation843()
        t = replace(a.trials[0],first_alert=None,net_r=None)
        r = discordance1151(replace(a,trials=(t,)+a.trials[1:]))[0]
        self.assertEqual((r.comparable,r.comparison_only_correct,r.both_correct),(2,1,1))
