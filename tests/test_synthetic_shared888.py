from dataclasses import replace
import unittest
from swing_trading.synthetic_shared879 import replay885,shared_report888
from test_synthetic_shared882 import terminals882
from swing_trading.synthetic_execution659 import Terminal666,Lifecycle666
from test_synthetic_execution659 import T


class SharedReport888Tests(unittest.TestCase):
    def test_deterministic_scope_and_evidence(self):
        e = terminals882()
        a = shared_report888(replay885(e))
        self.assertEqual(a,shared_report888(replay885(e)))
        t = Terminal666("order-0",Lifecycle666.CANCELLED,T,T,"fixture")
        b = shared_report888(replay885(replace(e,terminals=(t,))))
        self.assertNotEqual(a.evidence_digest,b.evidence_digest)
        self.assertFalse(a.actual_exchange_priority_verified)
        self.assertFalse(a.capital_or_settlement_verified)
        self.assertEqual(a.decision,"NO_TRADE")
