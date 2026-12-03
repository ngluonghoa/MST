import unittest
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import active_path975


class MultiActive975Tests(unittest.TestCase):
    def test_active_instruments_not_order_count(self):
        p = multi969(max_instruments=2)
        rows = active_path975(p)
        self.assertEqual(rows[0], ())
        self.assertEqual(rows[-1], (("SYNTH", "HOSE"), ("ZZZ", "HOSE")))
        with self.assertRaisesRegex(ValueError, "MST_975_SHARED_INSTRUMENT_LIMIT"):
            active_path975(multi969(max_instruments=1))
