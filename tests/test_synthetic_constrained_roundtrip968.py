import unittest
from test_synthetic_constrained_cash930 import cash930
from test_synthetic_constrained_mark954 import samples954
from test_synthetic_constrained_roundtrip964 import buy_samples964
from swing_trading.synthetic_constrained_roundtrip959 import roundtrip_report968
from swing_trading.synthetic_constrained_mark949 import report958


class RoundtripReport968Tests(unittest.TestCase):
    def test_evidence_bound_full_observed_report_no_market_claim(self):
        e = cash930()
        b = buy_samples964(e.replay.plan.buys)
        s = samples954(e)
        r = roundtrip_report968(e, b, s, 0, assume_iid=False)
        alt = roundtrip_report968(e, b, s, 1, assume_iid=False)
        self.assertEqual(r.liquidation, report958(e, s, 0, assume_iid=False))
        self.assertEqual(r.rows[len(b):], r.liquidation.rows)
        self.assertEqual(r.rows[0].equity, e.replay.plan.buys.budget.config.initial_cash)
        self.assertEqual(r.metrics, alt.metrics)
        self.assertNotEqual(r.digest, alt.digest)
        self.assertEqual(r.digest, roundtrip_report968(e, b, s, 0, assume_iid=False).digest)
        self.assertEqual(r.decision, "NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_drawdown_verified)
