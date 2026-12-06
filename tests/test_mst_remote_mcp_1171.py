import unittest

from dataclasses import replace
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, bind_public_client
from test_mst_remote_mcp_1170 import fixture_client

class CapabilityGateTests(unittest.TestCase):
    def test_all_explicit(self):
        c=fixture_client()
        e=AuthorizationMetadata(c.issuer,c.authorization_endpoint,c.token_endpoint,None)
        cap=AdvertisedCapabilities(True,True,False,False,True)
        self.assertEqual(bind_public_client("SSI",e,cap,c.client_id,c.redirect_uri),c)
        for k in ("authorization_code","pkce_s256","public_client"):
            with self.assertRaises(OAuthDenied):
                bind_public_client("SSI",e,replace(cap,**{k:False}),c.client_id,c.redirect_uri)

