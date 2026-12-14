import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, bind_public_client
from test_mst_remote_mcp_1170 import fixture_client


class IncompletePublicCapabilitiesTests(unittest.TestCase):
    def test_missing_capability_denied(self):
        c = fixture_client()
        e = AuthorizationMetadata(c.issuer,c.authorization_endpoint,c.token_endpoint,None)
        cap = AdvertisedCapabilities(True,True,False,False,True)
        self.assertEqual(bind_public_client("SSI",e,cap,c.client_id,c.redirect_uri),c)
        object.__delattr__(cap,"public_client")
        with self.assertRaisesRegex(OAuthDenied,"PUBLIC_PKCE_CAPABILITY_UNVERIFIED"):
            bind_public_client("SSI",e,cap,c.client_id,c.redirect_uri)
