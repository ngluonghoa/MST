import unittest
from fractions import Fraction as F
from test_synthetic_chain_benchmark1054 import rows1054
from swing_trading.synthetic_chain_benchmark1049 import comparison1055, Return1053


class CompoundComparison1055Tests(unittest.TestCase):
    def test_compound_not_arithmetic_mean_and_total_loss_reference(self):
        c = comparison1055(rows1054())
        self.assertEqual(c.primary_compound,F(2,25))
        self.assertEqual(c.reference_compound,F(21,100))
        self.assertEqual(c.compound_delta,F(-13,100))
        self.assertEqual(c.mean_cycle_delta,F(-1,20))
        self.assertEqual(c.relative_terminal_wealth,F(108,121))
        loss = comparison1055((Return1053(0,F(100),F(80),F(100),F(0)),))
        self.assertEqual(loss.reference_compound,F(-1))
        self.assertIsNone(loss.relative_terminal_wealth)
