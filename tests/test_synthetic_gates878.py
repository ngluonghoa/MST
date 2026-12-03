from dataclasses import replace
import unittest
from swing_trading.synthetic_gates869 import Stage878, gates878
from test_synthetic_gates875 import reproduction875
from test_synthetic_gates876 import link876


class Gates878Tests(unittest.TestCase):
    def test_ordered_blockers_and_no_promotion(self):
        a,b = reproduction875(),link876()
        r = gates878(a,b)
        self.assertEqual(tuple(k for k,_ in r.blocked_stages),tuple(s.value for s in Stage878))
        self.assertEqual(r.blocked_stages[1][1],"LICENSED_SOURCE_NOT_VERIFIED")
        self.assertFalse(r.release_approved)
        self.assertFalse(r.historical_backtest_run)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertNotEqual(r.evidence_digest,gates878(a,replace(b,outcomes=())).evidence_digest)
        with self.assertRaises(TypeError):
            replace(r,release_approved=True)
