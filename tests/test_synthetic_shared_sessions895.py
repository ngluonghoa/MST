from dataclasses import replace
import unittest
from swing_trading.synthetic_shared_sessions889 import replay895
from test_synthetic_shared_sessions892 import study892


class Replay895Tests(unittest.TestCase):
    def test_missing_reordered_or_altered_trace(self):
        r = replay895(study892())
        a,b = r.traces
        for rows in ((a,), (b,a), (a,replace(b,opening_remaining=a.opening_remaining))):
            with self.assertRaises(ValueError):
                replace(r,traces=rows)
