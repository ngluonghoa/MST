import unittest
from dataclasses import replace
from test_synthetic_benchmark_bundle1099 import input1099
from swing_trading.synthetic_benchmark_detail1119 import buy_quotes1123


class BuyQuotes1123Tests(unittest.TestCase):
    def test_actual_capacity_conservation(self):
        b = input1099().study.primary.cycles[0].plan.books[0]
        rows = buy_quotes1123("primary",0,b.replay.plan.buys.budget.replay)
        self.assertTrue(rows)
        with self.assertRaisesRegex(ValueError,"CAPACITY_CONSERVATION"):
            replace(rows[0],unused=rows[0].unused+1)
