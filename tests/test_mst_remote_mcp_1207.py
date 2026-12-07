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

class ReceiptTests(unittest.TestCase):
    def test_no_secret_or_authority(self):
        i=prepare_registration(binding())
        r=registration_receipt(i,201,"application/json",body())
        self.assertNotIn("fictional-client",repr(r))
        self.assertEqual(len(r.request_sha256),64)
        for key in ("authenticated","live_market_data_read","retention_authorized","cache_publication_authorized","trading_authorized"):
            self.assertIs(getattr(r,key),False)
