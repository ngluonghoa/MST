import unittest
from swing_trading.synthetic_portfolio_metrics699 import holding_duration704
from test_synthetic_portfolio_metrics699 import scope699


class Duration704Tests(unittest.TestCase):
    def test_realized_duration_and_open_censoring(self):
        r = holding_duration704(scope699())
        self.assertEqual((r.realized_shares,r.remaining_shares),(100,0))
        self.assertEqual((r.weighted_mean_seconds,r.min_seconds,r.max_seconds),(0,0,0))
        empty = holding_duration704(scope699(False))
        self.assertEqual((empty.realized_shares,empty.remaining_shares),(0,100))
        self.assertIsNone(empty.weighted_mean_seconds)
        self.assertIsNone(empty.min_seconds)
        self.assertIsNone(empty.max_seconds)
