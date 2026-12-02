import unittest
from swing_trading.synthetic_concurrent_cycle789 import ConcurrentChain795,chain_report798
from swing_trading.synthetic_roundtrip779 import equity_rows783
from test_synthetic_concurrent_cycle793 import cycles793


class Report798Tests(unittest.TestCase):
    def test_marked_chain_equity_and_deterministic_scope(self):
        a,b = cycles793()
        chain = ConcurrentChain795((a,b))
        r = chain_report798(chain)
        self.assertEqual(r,chain_report798(chain))
        self.assertEqual(r.equity.points,sum(len(equity_rows783(c.evidence)) for c in chain.cycles))
        self.assertNotEqual(r.digest,chain_report798(ConcurrentChain795((a,))).digest)
        self.assertFalse(r.validated_backtest)
        self.assertEqual(r.decision,"NO_TRADE")
