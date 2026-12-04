import unittest
from dataclasses import replace
from test_synthetic_benchmark_bundle1099 import input1099
from swing_trading.synthetic_benchmark_detail1119 import sell_quotes1124, _sell_capacity1124


class SellQuotes1124Tests(unittest.TestCase):
    def test_settlement_bound_preserved(self):
        b = input1099().study.primary.cycles[0].plan.books[0]
        rows = sell_quotes1124("primary",0,b.replay)
        self.assertTrue(rows)
        with self.assertRaisesRegex(ValueError,"SETTLED_ELIGIBLE_CAPACITY"):
            _sell_capacity1124(replace(rows[0],settled_before=-1))
