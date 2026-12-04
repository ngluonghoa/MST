import unittest
from test_synthetic_ablation843 import ablation843
from swing_trading.synthetic_ablation_archive1149 import pairs1150
from fractions import Fraction


class Pairs1150Tests(unittest.TestCase):
    def test_no_trade_not_zero_return(self):
        rows = pairs1150(ablation843())
        self.assertEqual(len(rows),6)
        self.assertEqual([r.delta for r in rows if r.case_id=="a"],[Fraction(0)]*3)
        self.assertTrue(all(r.delta is None and r.disposition=="OUTCOME_NOT_AVAILABLE" for r in rows if r.case_id=="b"))
