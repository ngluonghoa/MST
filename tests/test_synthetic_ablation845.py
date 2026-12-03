from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import latency845
from test_synthetic_ablation843 import ablation843


class Latency845Tests(unittest.TestCase):
    def test_matched_true_alert_latency_only(self):
        a = ablation843()
        for r in latency845(a):
            self.assertEqual((r.matched_true_alerts,r.mean_seconds,r.earliest_seconds,r.latest_seconds),
                             (1,86400,86400,86400))
        t = replace(a.trials[0],first_alert=None,net_r=None)
        for r in latency845(replace(a,trials=(t,)+a.trials[1:])):
            self.assertEqual(r.matched_true_alerts,0)
            self.assertIsNone(r.mean_seconds)
