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

class EchoTests(unittest.TestCase):
    def test_exact_echo(self):
        validate_registration_echo(binding(),response())
        for extra in ({"redirect_uris":[REDIRECT,REDIRECT]},{"grant_types":["authorization_code","refresh_token"]},{"response_types":["token"]},{"token_endpoint_auth_method":"client_secret_basic"}):
            with self.assertRaises(RegistrationDenied):
                validate_registration_echo(binding(),dict(response(),**extra))
        r=response(); del r["redirect_uris"]
        with self.assertRaises(RegistrationDenied):
            validate_registration_echo(binding(),r)
