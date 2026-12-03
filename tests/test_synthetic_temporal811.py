from dataclasses import replace
import unittest
from swing_trading.synthetic_temporal809 import Footprint811
from test_synthetic_temporal809 import day


def sample811(key="a",start=0,end=1):
    return Footprint811(key,day(start),day(start),day(end),day(end),day(end))


class Footprint811Tests(unittest.TestCase):
    def test_feature_visibility_and_longest_exposure(self):
        a = sample811()
        self.assertEqual(a.exposure_end,day(1))
        self.assertEqual(replace(a,holding_end=day(3)).exposure_end,day(3))
        for changes in ({"sample_id":""},{"feature_known_at":day(1)},
                        {"label_end":day(0)},{"label_known_at":day(0)},{"holding_end":day(-1)}):
            with self.assertRaises(ValueError):
                replace(a,**changes)
