from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import Mode840,Ablation843
from test_synthetic_ablation840 import workload840
from test_synthetic_ablation842 import trial842
from test_synthetic_temporal809 import day


def ablation843():
    return Ablation843(workload840(),tuple(trial842(m,k,k=="a") for m in Mode840 for k in ("a","b")))


class Ablation843Tests(unittest.TestCase):
    def test_matched_sources_and_complete_matrix(self):
        a = ablation843()
        t = a.trials[0]
        for trials in (a.trials[1:],(a.trials[1],)+a.trials[1:],
                       (replace(t,source_snapshot="other"),)+a.trials[1:],
                       (replace(t,first_alert=day(3)),)+a.trials[1:],
                       (replace(t,scans=(),first_alert=None,net_r=None),)+a.trials[1:]):
            with self.assertRaises(ValueError):
                replace(a,trials=trials)
