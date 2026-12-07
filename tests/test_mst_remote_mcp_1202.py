import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import *

HOST = "https://ai.vcbs.com.vn"
REDIRECT = "https://example.org/oauth/callback"
def policy():
    return RegistrationPolicy("VCBS", AuthorizationMetadata(HOST, HOST+"/authorize", HOST+"/token", HOST+"/register"),
                              AdvertisedCapabilities(True, True, True, False, True))

class IntentTests(unittest.TestCase):
    def test_exact_endpoint_and_body(self):
        import json
        b=RedirectBinding(policy(),REDIRECT)
        i=prepare_registration(b)
        self.assertEqual(i.endpoint,HOST+"/register")
        self.assertEqual(json.loads(i.body),registration_metadata(b))
        self.assertNotIn("redirect_uris",repr(i))
