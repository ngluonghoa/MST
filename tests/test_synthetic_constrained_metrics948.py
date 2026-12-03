import unittest
from dataclasses import replace
from test_synthetic_constrained_cash930 import cash930
from swing_trading.synthetic_constrained_cash929 import report938
from swing_trading.synthetic_constrained_metrics939 import report948


class Report948Tests(unittest.TestCase):
    def test_exact_cash_evidence_digest_and_authority_boundary(self):
        evidence = cash930()
        r = report948(evidence, assume_iid=False)
        self.assertEqual(r.equity, report938(evidence).equity)
        self.assertEqual(r.holding.realized_shares, r.orders.sell.executed_shares)
        self.assertEqual(r.distribution.count, r.quality.closed_count)
        changed = report948(replace(evidence, receipts=()), assume_iid=False)
        self.assertNotEqual(r.digest, changed.digest)
        self.assertEqual(r.quality, changed.quality)
        self.assertEqual(r.orders, changed.orders)
        self.assertGreater(r.equity.cash, changed.equity.cash)
        self.assertEqual(r.decision, "NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_drawdown_verified)
