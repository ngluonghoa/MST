import unittest
from test_synthetic_chain_benchmark1050 import study1050
from swing_trading.synthetic_chain_benchmark1049 import windows1051, _scope1051


class MatchedWindows1051Tests(unittest.TestCase):
    def test_same_exact_windows_not_cross_cycle_pairing(self):
        s = study1050()
        rows = windows1051(s)
        self.assertEqual(tuple(r.end for r in rows),tuple(c.plan.cutoff for c in s.primary.cycles))
        with self.assertRaisesRegex(ValueError, "MST_1051_EXACT_MATCHED_WINDOWS"):
            _scope1051(*s.primary.cycles)
