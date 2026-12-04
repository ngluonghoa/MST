import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import turnover1074


class PairedTurnover1074Tests(unittest.TestCase):
    def test_original_capital_and_no_mismatched_funding(self):
        pairs = pairs1070()
        r = turnover1074(pairs)
        self.assertEqual(r.primary.two_sided_turnover,
                         (r.primary.buy_notional+r.primary.sell_notional)/r.primary.initial_cash)
        self.assertEqual(r.two_sided_delta,F(0))
        p = pairs[0]
        other = replace(p.reference,turnover=replace(p.reference.turnover,initial_capital=F(1)))
        with self.assertRaisesRegex(ValueError,"COMMON_INITIAL_CAPITAL"):
            turnover1074((replace(p,reference=other),)+pairs[1:])
        other = replace(other,turnover=replace(other.turnover,initial_capital=F(0)))
        with self.assertRaisesRegex(ValueError,"POSITIVE_INITIAL_CAPITAL"):
            turnover1074((replace(p,reference=other),)+pairs[1:])
