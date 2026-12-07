import unittest
import json
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import *

HOST = "https://ai.vcbs.com.vn"
REDIRECT = "https://example.org/oauth/callback"
def policy():
    return RegistrationPolicy("VCBS", AuthorizationMetadata(HOST, HOST+"/authorize", HOST+"/token", HOST+"/register"),
                              AdvertisedCapabilities(True, True, True, False, True))
def binding():
    return RedirectBinding(policy(),REDIRECT)
def response():
    return dict(registration_metadata(binding()),client_id="fictional-client")
def body():
    return json.dumps(response()).encode()

class ClientIdTests(unittest.TestCase):
    def test_client_id_and_no_credential(self):
        self.assertEqual(registered_client_id(response()),"fictional-client")
        for extra in ({"client_id":"bad id"},{"client_secret":"fictional"},{"registration_access_token":"fictional"},{"registration_client_uri":HOST+"/manage"}):
            with self.assertRaises(RegistrationDenied):
                registered_client_id(dict(response(),**extra))
