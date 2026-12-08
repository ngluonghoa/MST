import unittest
from scripts.mst_remote_mcp_dcr1199 import *
HOST="https://mcp.dnse.com.vn"
def endpoints():
    return AuthorizationMetadata(HOST,HOST+"/authorize",HOST+"/token",HOST+"/register")
def policy():
    return RegistrationPolicy("DNSE",endpoints(),AdvertisedCapabilities(True,True,True,True,True))
class DnseDcrTests(unittest.TestCase):
    def test_dnse_dcr_intent(self):
        p=policy()
        self.assertEqual(prepare_registration(RedirectBinding(p,"https://example.org/callback")).endpoint,HOST+"/register")
        with self.assertRaises(RegistrationDenied):
            RegistrationPolicy("DNSE",AuthorizationMetadata(HOST,HOST+"/a",HOST+"/t","https://example.org/r"),p.capabilities)
