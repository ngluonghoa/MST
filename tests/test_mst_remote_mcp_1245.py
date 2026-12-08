import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1244 import bundle

class ObservedProviderTests(unittest.TestCase):
    def test_two_observed_providers_and_ssi_hold(self):
        d=observed_provider(bundle(),"DNSE")
        v=observed_provider(bundle(),"VCBS")
        self.assertTrue(d.capabilities.refresh_token)
        self.assertFalse(v.capabilities.refresh_token)
        self.assertEqual(v.endpoints.issuer,"https://ai.vcbs.com.vn/api")
        self.assertNotEqual(d.projection_sha256,v.projection_sha256)
        for name in ("SSI","dnse","UNKNOWN"):
            with self.assertRaises(ObservedDenied):
                observed_provider(bundle(),name)
        with self.assertRaises(ObservedDenied):
            require_provider(replace(d,endpoints=v.endpoints))
