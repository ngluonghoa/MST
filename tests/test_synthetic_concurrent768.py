from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent759 import concurrent_result765,concurrent_report768
from test_synthetic_concurrent760 import plan760


class Report768Tests(unittest.TestCase):
    def test_exact_replay_digest_and_no_authority(self):
        p = plan760()
        r = concurrent_result765(p)
        a = concurrent_report768(r)
        self.assertEqual(a,concurrent_report768(r))
        self.assertEqual(a.available_cash,a.settled_cash-a.cash_reserved)
        self.assertEqual(a.position_risk,r.final.total_risk)
        self.assertEqual(a.exposure.max_instruments,2)
        self.assertEqual(a.decision,"NO_TRADE")
        self.assertFalse(a.validated_backtest)
        self.assertNotEqual(a.digest,concurrent_report768(concurrent_result765(replace(p,buys=()))).digest)
        with self.assertRaises(ValueError):
            concurrent_report768(None)
