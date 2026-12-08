import unittest
from scripts.mst_remote_mcp_observed1244 import *
from test_mst_remote_mcp_1246 import qualified

REDIRECT="https://example.com/mst/callback"
class ObservedRegistrationTests(unittest.TestCase):
    def test_exact_observed_registration_and_refresh(self):
        v=observed_registration(qualified(),REDIRECT)
        self.assertEqual(prepare_registration(v).endpoint,"https://ai.vcbs.com.vn/api/oauth/register")
        d=observed_registration(qualified("DNSE"),REDIRECT,allow_refresh=True)
        self.assertEqual(prepare_registration(d).endpoint,"https://mcp.dnse.com.vn/oauth2/register")
        with self.assertRaises(ObservedDenied):
            observed_registration(qualified(),REDIRECT,allow_refresh=True)
        with self.assertRaises(ValueError):
            observed_registration(qualified(),"http://example.com/callback")
