import unittest
from test_synthetic_multi_cash979 import multi_cash979
from test_synthetic_multi_roundtrip1004 import samples1004
from test_synthetic_multi_mark994 import samples994
from swing_trading.synthetic_multi_roundtrip999 import report1008


class MultiRoundtripReport1008Tests(unittest.TestCase):
    def test_exact_digest_and_no_historical_authority(self):
        p = multi_cash979()
        b,s = samples1004(p.buys),samples994(p)
        r = report1008(p,b,s,0)
        self.assertEqual(r,report1008(p,b,s,0))
        self.assertNotEqual(r.digest,report1008(p,b,s,1).digest)
        self.assertEqual(r.rows[len(b):],r.liquidation.rows)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_drawdown_verified)
