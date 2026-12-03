from dataclasses import replace
import unittest
from swing_trading.synthetic_temporal809 import Selection817
from test_synthetic_temporal809 import day
from test_synthetic_temporal810 import plan810
from test_synthetic_temporal811 import sample811


def selection817():
    return Selection817(plan810(),(sample811("train",0,1),sample811("val",5,6)),
                        ("candidate-a","candidate-b"),"candidate-a",("val",),day(9))


class Selection817Tests(unittest.TestCase):
    def test_preholdout_freeze_exact_candidate_and_samples(self):
        s = selection817()
        self.assertEqual(s.selected_id,"candidate-a")
        for changes in ({"selected_id":"other"},{"candidate_ids":("candidate-a","candidate-a")},
                        {"frozen_at":day(11)},{"scoring_ids":("train",)},
                        {"samples":s.samples+(sample811("future",10,11),)},
                        {"samples":s.samples[1:]}):
            with self.assertRaises(ValueError):
                replace(s,**changes)
