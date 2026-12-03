import unittest
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from swing_trading.synthetic_constrained_mark949 import report958
from swing_trading.synthetic_constrained_metrics939 import report948


class MarkReport958Tests(unittest.TestCase):
    def test_exact_evidence_binding_no_historical_claim(self):
        e = cash930()
        samples = samples954(e)
        r = report958(e, samples, 0, assume_iid=False)
        other = report958(e, samples, 1, assume_iid=False)
        self.assertEqual(r.execution, report948(e, assume_iid=False))
        self.assertEqual(r.metrics, other.metrics)
        self.assertNotEqual(r.digest, other.digest)
        self.assertEqual(r.digest, report958(e, samples, 0, assume_iid=False).digest)
        self.assertEqual(r.scope, "SYNTHETIC_POST_BUY_OBSERVED_MARKS_ONLY")
        self.assertEqual(r.decision, "NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_drawdown_verified)
