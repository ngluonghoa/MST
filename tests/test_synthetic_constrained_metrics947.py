import unittest
from dataclasses import replace
from fractions import Fraction
from test_synthetic_settled919 import plan919
from swing_trading.synthetic_settled919 import replay925
from swing_trading.synthetic_constrained_metrics939 import uncertainty947


class Uncertainty947Tests(unittest.TestCase):
    def test_nominal_intervals_never_imply_independence_or_empty_samples(self):
        replay = replay925(replace(plan919(), releases=()))
        absent = uncertainty947(replay, assume_iid=False)
        self.assertIsNone(absent.buy_any_fill_interval)
        self.assertIsNone(absent.sell_any_fill_interval)
        self.assertFalse(absent.iid_assumed_not_verified)
        nominal = uncertainty947(replay, assume_iid=True)
        self.assertTrue(nominal.iid_assumed_not_verified)
        self.assertIsNone(nominal.closed_win_interval)
        self.assertEqual(nominal.sell_any_fill_interval[0], 0.0)
        self.assertGreater(nominal.sell_any_fill_interval[1], 0.0)
        with self.assertRaises(ValueError):
            uncertainty947(replay, assume_iid="yes")
