import unittest
from dataclasses import replace
from test_synthetic_multi_regime1021 import study1021
from swing_trading.synthetic_multi_regime1019 import report1028


class RegimeReport1028Tests(unittest.TestCase):
    def test_evidence_digest_and_no_market_or_historical_authority(self):
        s = study1021()
        r = report1028(s,assume_iid=False)
        self.assertEqual(r,report1028(s,assume_iid=False))
        self.assertNotEqual(r.digest,report1028(s,assume_iid=True).digest)
        self.assertNotEqual(r.digest,report1028(replace(s,observations=()),assume_iid=False).digest)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.market_regime_verified)
        self.assertFalse(r.historical_performance_verified)
