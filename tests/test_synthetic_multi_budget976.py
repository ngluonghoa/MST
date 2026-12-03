import unittest
from dataclasses import replace
from test_synthetic_multi_budget969 import multi969
from swing_trading.synthetic_multi_budget969 import trace976


class MultiTrace976Tests(unittest.TestCase):
    def test_immutable_exact_trace_and_all_limits(self):
        p = multi969()
        t = trace976(p)
        with self.assertRaisesRegex(ValueError, "MST_976_EXACT_TRACE"):
            replace(t, states=t.states[:-1])
        with self.assertRaisesRegex(ValueError, "MST_975_SHARED_INSTRUMENT_LIMIT"):
            trace976(multi969(max_instruments=1))
