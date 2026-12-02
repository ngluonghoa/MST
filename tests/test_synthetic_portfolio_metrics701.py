import unittest
from swing_trading.synthetic_portfolio_metrics699 import ClosedLot701, closed_lots701
from test_synthetic_portfolio_metrics699 import scope699


class Closed701Tests(unittest.TestCase):
    def test_closed_lot_not_fill_count(self):
        a, = closed_lots701(scope699())
        self.assertEqual(a.net_pnl,scope699().state.sales[0].net_pnl)
        self.assertEqual(a.net_r,a.net_pnl/a.lot.reserved_risk)
        self.assertEqual(closed_lots701(scope699(False)),())
        for outcomes in ((),a.outcomes*2,(None,)):
            with self.assertRaises(ValueError):
                ClosedLot701(a.lot,outcomes)
        with self.assertRaises(ValueError):
            ClosedLot701(None,a.outcomes)
