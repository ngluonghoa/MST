import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import *

HOST = "https://ai.vcbs.com.vn"
REDIRECT = "https://example.org/oauth/callback"
def policy():
    return RegistrationPolicy("VCBS", AuthorizationMetadata(HOST, HOST+"/authorize", HOST+"/token", HOST+"/register"),
                              AdvertisedCapabilities(True, True, True, False, True))

class RedirectTests(unittest.TestCase):
    def test_exact_https_only(self):
        self.assertEqual(RedirectBinding(policy(),REDIRECT).redirect_uri,REDIRECT)
        for value in ("http://example.org/cb","https://example.org/cb?x=1"):
            with self.assertRaises(ValueError):
                RedirectBinding(policy(),value)
