import unittest
from dataclasses import replace
from test_synthetic_chain_regime1039 import chain_study1039
from swing_trading.synthetic_chain_regime1039 import report1048


class ChainRegimeReport1048Tests(unittest.TestCase):
    def test_content_bound_report_and_no_historical_authority(self):
        s = chain_study1039()
        r = report1048(s)
        a,b = s.studies
        changed = replace(s, studies=(replace(a, observations=()),b))
        self.assertNotEqual(r.digest,report1048(changed).digest)
        self.assertEqual(r.decision,"NO_TRADE")
        self.assertFalse(r.sensitivity_is_confidence_interval)
        self.assertFalse(r.historical_performance_verified)
        self.assertFalse(r.market_regime_verified)
