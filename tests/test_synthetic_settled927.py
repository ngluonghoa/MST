from dataclasses import replace
from fractions import Fraction
import unittest
from swing_trading.synthetic_settled919 import replay925,residual927
from test_synthetic_settled919 import plan919


class Residual927Tests(unittest.TestCase):
    def test_unreleased_holdings_and_cost_remain_intact(self):
        p = plan919()
        rows = residual927(replay925(replace(p,releases=())))
        self.assertEqual(sum(r.remaining for r in rows),600)
        self.assertEqual(sum((r.residual_cost for r in rows),Fraction(0)),Fraction(57117,10))
        rows = residual927(replay925(p))
        self.assertEqual(sum(r.remaining for r in rows),0)
