import unittest
from fractions import Fraction as F
from test_synthetic_benchmark_execution1070 import pairs1070
from swing_trading.synthetic_benchmark_execution1069 import execution1075, execution_delta1076, _rate_delta1076, _pool_rates1075


class PairedFillDelta1076Tests(unittest.TestCase):
    def test_side_specific_deltas_and_empty_denominator(self):
        e = execution1075(pairs1070())
        d = execution_delta1076(e)
        self.assertEqual(d.buy.share_fill_delta,F(0))
        self.assertEqual(d.sell.share_fill_delta,F(0))
        self.assertEqual(d.combined.zero_fill_order_delta,0)
        self.assertIsNone(_rate_delta1076(e.primary.buy,_pool_rates1075(())).share_fill_delta)
        with self.assertRaisesRegex(ValueError,"EXACT_EXECUTION"):
            execution_delta1076(None)
