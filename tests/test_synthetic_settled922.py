from dataclasses import replace
import unittest
from swing_trading.synthetic_settled919 import preview922
from test_synthetic_settled919 import plan919


class Preview922Tests(unittest.TestCase):
    def test_cap_before_matching_not_after_fill(self):
        p = plan919()
        self.assertEqual(sum(f.shares for f in preview922(p,0)),300)
        self.assertEqual(preview922(replace(p,releases=()),0),())
        one = replace(p,releases=p.releases[:1])
        self.assertLessEqual(sum(f.shares for f in preview922(one,0)),300)
