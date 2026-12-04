import unittest
from fractions import Fraction as F
from dataclasses import replace
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import execution1075, _pool_rates1075, _orders1075


class PairedExecution1075Tests(unittest.TestCase):
    def test_exact_weighted_counts_and_side_reconciliation(self):
        p = pairs1070()
        r = execution1075(p)
        self.assertEqual(r.primary,r.reference)
        self.assertEqual(r.primary.combined.share_fill_rate,
                         F(r.primary.combined.executed_shares,r.primary.combined.requested_shares))
        self.assertIsNone(_pool_rates1075(()).share_fill_rate)
        with self.assertRaisesRegex(ValueError,"ORDER_DENOMINATORS"):
            _pool_rates1075((replace(r.primary.buy,tracked_orders=999),))
        with self.assertRaisesRegex(ValueError,"SIDE_TOTALS"):
            _orders1075((replace(r.primary,combined=r.primary.buy),))
