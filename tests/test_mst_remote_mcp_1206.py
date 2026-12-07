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

class ClientBindingTests(unittest.TestCase):
    def test_exact_intent(self):
        i=prepare_registration(binding())
        c=registered_client(i,201,"application/json",body())
        self.assertEqual(c.client_id,"fictional-client")
        self.assertEqual(c.redirect_uri,REDIRECT)
        with self.assertRaises(RegistrationDenied):
            registered_client(RegistrationIntent(i.binding,HOST+"/other",i.body),201,"application/json",body())
