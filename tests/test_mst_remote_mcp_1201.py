import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import *

HOST = "https://ai.vcbs.com.vn"
REDIRECT = "https://example.org/oauth/callback"
def policy():
    return RegistrationPolicy("VCBS", AuthorizationMetadata(HOST, HOST+"/authorize", HOST+"/token", HOST+"/register"),
                              AdvertisedCapabilities(True, True, True, False, True))

class MetadataTests(unittest.TestCase):
    def test_public_code_only(self):
        obj=registration_metadata(RedirectBinding(policy(),REDIRECT))
        self.assertEqual(obj["redirect_uris"],[REDIRECT])
        self.assertEqual(obj["grant_types"],["authorization_code"])
        self.assertEqual(obj["token_endpoint_auth_method"],"none")
        self.assertNotIn("client_secret",obj)
