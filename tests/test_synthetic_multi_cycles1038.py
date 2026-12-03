import unittest
from dataclasses import replace
from test_synthetic_multi_cycles1032 import chain1032
from test_synthetic_multi_cycles1037 import marks1037
from swing_trading.synthetic_multi_cycles1029 import report1038


class ChainReport1038Tests(unittest.TestCase):
    def test_exact_digest_and_no_real_authority(self):
        c = chain1032()
        s = marks1037(c)
        r = report1038(c,s)
        changed = (replace(s[0],max_age_seconds=1),)+s[1:]
        self.assertNotEqual(r.digest,report1038(c,changed).digest)
        self.assertEqual(r.cash.final_cash,r.marked.rows[-1].equity)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.real_settlement_verified)
