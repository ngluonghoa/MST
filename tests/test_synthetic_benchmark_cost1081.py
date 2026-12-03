import unittest
from test_synthetic_benchmark_cost1079 import replay1079
from swing_trading.synthetic_benchmark_cost1079 import sells1081
from swing_trading.synthetic_constrained_cash929 import sales929


class SellCosts1081Tests(unittest.TestCase):
    def test_exact_proceeds_and_all_sell_components(self):
        replay = replay1079()
        rows = sells1081(replay)
        self.assertEqual(len(rows),len(sales929(replay)))
        self.assertEqual(sum(r.cash_delta for r in rows),sum(s.proceeds for s in sales929(replay)))
        for row in rows:
            self.assertEqual(row.cash_delta,row.gross-row.commission-row.tax-row.slippage)
