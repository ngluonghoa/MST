from dataclasses import replace
import unittest
from swing_trading.synthetic_concurrent_sell769 import ConcurrentRoundTrip777,concurrent_sell774
from swing_trading.synthetic_concurrent759 import concurrent_result765
from test_synthetic_concurrent_sell771 import receipts771


class RoundTrip777Tests(unittest.TestCase):
    def test_exact_shared_buy_to_sell_state(self):
        b,e = receipts771()
        s = concurrent_sell774(e)
        r = ConcurrentRoundTrip777(b,s)
        self.assertEqual(r.buy.final,r.sell.evidence.plan.initial.base)
        for args in ((None,s),(b,None),(concurrent_result765(replace(b.plan,buys=())),s)):
            with self.assertRaises(ValueError):
                ConcurrentRoundTrip777(*args)
