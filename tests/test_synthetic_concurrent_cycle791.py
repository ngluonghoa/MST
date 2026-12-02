import unittest
from swing_trading.synthetic_concurrent_cycle789 import reconciled791
from swing_trading.synthetic_experiment709 import lifecycle_metrics714
from test_synthetic_roundtrip779 import trip779


class Book791Tests(unittest.TestCase):
    def test_full_reconciliation_and_pooled_side_denominator(self):
        t = trip779()
        b = reconciled791(t)
        r = lifecycle_metrics714(b)
        self.assertEqual((r.filled_orders,r.rates.tracked_orders,r.rates.executed_shares),(4,4,800))
        self.assertEqual(r.rates.requested_shares,800)
        self.assertEqual(b.book.submissions.scope.state,t.sell.final)
        with self.assertRaises(ValueError):
            reconciled791(None)
