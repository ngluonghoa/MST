import unittest
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import outcomes1071


class PairedLotCounts1071Tests(unittest.TestCase):
    def test_pooled_denominator_and_order_guard(self):
        pairs = pairs1070()
        r = outcomes1071(pairs)
        self.assertEqual(r.primary.count,sum(len(p.primary.lots) for p in pairs))
        self.assertEqual(r.primary,r.reference)
        for invalid in ((),tuple(reversed(pairs))):
            with self.assertRaisesRegex(ValueError,"MST_1071"):
                outcomes1071(invalid)
