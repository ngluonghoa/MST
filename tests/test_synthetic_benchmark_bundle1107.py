import unittest
from functools import lru_cache
from fractions import Fraction as F
from test_synthetic_benchmark_bundle1099 import input1099
from swing_trading.synthetic_benchmark_bundle1099 import review1107


@lru_cache(maxsize=1)
def review_fixture1107():
    return review1107(input1099())


class IntegratedReview1107Tests(unittest.TestCase):
    def test_exact_complete_rebuild_and_no_trade(self):
        r = review_fixture1107()
        self.assertEqual(len(r.input_digest),64)
        self.assertEqual(len(r.digest),64)
        self.assertEqual(r.active_return,F(0))
        self.assertEqual(r.closed_lots[0],r.closed_lots[1])
        self.assertEqual(r.realized_shares[0],r.realized_shares[1])
        self.assertFalse(r.historical_performance_verified)
        self.assertEqual(r.decision,"NO_TRADE")
