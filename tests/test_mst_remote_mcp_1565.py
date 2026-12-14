import unittest
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, bind_public_client
from test_mst_remote_mcp_1170 import fixture_client


class IncompletePublicEndpointTests(unittest.TestCase):
    def test_missing_token_endpoint_denied(self):
        c = fixture_client()
        cap = AdvertisedCapabilities(True,True,False,False,True)
        e = AuthorizationMetadata(c.issuer,c.authorization_endpoint,c.token_endpoint,None)
        object.__delattr__(e,"token_endpoint")
        with self.assertRaisesRegex(OAuthDenied,"CLIENT_ENDPOINT_IDENTITY_DENIED"):
            bind_public_client("SSI",e,cap,c.client_id,c.redirect_uri)
