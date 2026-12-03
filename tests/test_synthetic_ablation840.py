from dataclasses import replace
import unittest
from swing_trading.synthetic_ablation839 import Workload840
from test_synthetic_ablation839 import opportunity839
from test_synthetic_temporal809 import day


def workload840():
    return Workload840((opportunity839(),opportunity839("b",False)),day(6),
                       "label-v1","source-v1","cost-v1")


class Workload840Tests(unittest.TestCase):
    def test_explicit_common_scope(self):
        w = workload840()
        self.assertEqual(len(w.cases),2)
        for changes in ({"cases":()},{"cases":(w.cases[0],w.cases[0])},
                        {"report_at":day(4)},{"source_policy":""},{"label_policy":""},
                        {"cost_policy":""},{"cases":(None,)}):
            with self.assertRaises(ValueError):
                replace(w,**changes)
