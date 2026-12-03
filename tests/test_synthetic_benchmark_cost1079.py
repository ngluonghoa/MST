import unittest
from fractions import Fraction as F
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_shared_budget899 import _fills900
from swing_trading.synthetic_benchmark_cost1079 import fill1079
from swing_trading.synthetic_execution659 import fill_cash667


def replay1079():
    return study1050().primary.cycles[0].plan.books[0].replay


class FillCosts1079Tests(unittest.TestCase):
    def test_exact_scaled_components_and_units(self):
        f,r = _fills900(replay1079().plan.buys.budget)[0]
        row = fill1079(f,r.terms,F(3))
        c = fill_cash667(f,r.terms,f.known_utc)
        self.assertEqual(row.gross,c.gross*3)
        self.assertEqual(row.commission,c.commission*3)
        self.assertEqual(row.tax,F(0))
        self.assertEqual(row.slippage,c.slippage*3)
        self.assertEqual(row.cash_delta,c.cash_delta*3)
        with self.assertRaisesRegex(ValueError,"EXACT_POSITIVE_UNITS"):
            fill1079(f,r.terms,F(0))
