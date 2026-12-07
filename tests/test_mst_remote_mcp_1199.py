import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_dcr1199 import *

HOST = "https://ai.vcbs.com.vn"
REDIRECT = "https://example.org/oauth/callback"
def policy():
    return RegistrationPolicy("VCBS", AuthorizationMetadata(HOST, HOST+"/authorize", HOST+"/token", HOST+"/register"),
                              AdvertisedCapabilities(True, True, True, False, True))

class RegistrationPolicyTests(unittest.TestCase):
    def test_vcbs_only_and_capabilities(self):
        p=policy()
        self.assertEqual(p.provider,"VCBS")
        with self.assertRaises(RegistrationDenied):
            RegistrationPolicy("SSI",p.endpoints,p.capabilities)
        with self.assertRaises(RegistrationDenied):
            RegistrationPolicy("VCBS",p.endpoints,AdvertisedCapabilities(True,False,True,False,True))
    def test_endpoint_collision_and_foreign_host(self):
        p=policy()
        for url in (HOST+"/token","https://evil.example/register",None):
            with self.assertRaises(RegistrationDenied):
                RegistrationPolicy("VCBS",AuthorizationMetadata(HOST,HOST+"/authorize",HOST+"/token",url),p.capabilities)
