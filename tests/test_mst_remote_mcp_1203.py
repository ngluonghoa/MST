import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import *

HOST = "https://ai.vcbs.com.vn"
REDIRECT = "https://example.org/oauth/callback"
def policy():
    return RegistrationPolicy("VCBS", AuthorizationMetadata(HOST, HOST+"/authorize", HOST+"/token", HOST+"/register"),
                              AdvertisedCapabilities(True, True, True, False, True))

class ResponseTests(unittest.TestCase):
    def test_status_and_duplicate_json(self):
        self.assertEqual(registration_response(201,"application/json",b'{"client_id":"fictional"}')["client_id"],"fictional")
        for status,kind,body in ((200,"application/json",b'{}'),(201,"text/html",b'{}'),(201,"application/json",b'{"x":1,"x":2}'),(201,"application/json",b'{"error":"secret"}')):
            with self.assertRaises(RegistrationDenied):
                registration_response(status,kind,body)
