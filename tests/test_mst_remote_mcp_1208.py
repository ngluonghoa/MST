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

class GuardTests(unittest.TestCase):
    def test_one_use_and_ambiguous_hold(self):
        g=RegistrationGuard(binding())
        i=g.begin()
        self.assertEqual(g.complete(i,201,"application/json",body()).client_id,"fictional-client")
        with self.assertRaises(RegistrationDenied):
            g.complete(i,201,"application/json",body())
        h=RegistrationGuard(binding()); j=h.begin(); h.abandon_ambiguous(j)
        with self.assertRaises(RegistrationDenied):
            h.complete(j,201,"application/json",body())
        with self.assertRaises(RegistrationDenied):
            h.begin()
    def test_bad_response_is_terminal(self):
        g=RegistrationGuard(binding()); i=g.begin()
        with self.assertRaises(RegistrationDenied):
            g.complete(i,503,"application/json",b'{}')
        with self.assertRaises(RegistrationDenied):
            g.complete(i,201,"application/json",body())
