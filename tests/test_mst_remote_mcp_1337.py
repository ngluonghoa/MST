import unittest
from dataclasses import replace

from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, AdvertisedCapabilities
from scripts.mst_remote_mcp_oauth1169 import OAuthDenied, bind_public_client
from test_mst_remote_mcp_1170 import fixture_client


class AdvertisedCapabilityTypeTests(unittest.TestCase):
    def test_untyped_capability_and_endpoint_records_denied(self):
        client = fixture_client()
        endpoints = AuthorizationMetadata(client.issuer, client.authorization_endpoint, client.token_endpoint, None)
        caps = AdvertisedCapabilities(True, True, False, False, True)
        for bad in (replace(caps, refresh_token=1), replace(caps, dynamic_registration=0)):
            with self.assertRaises(OAuthDenied):
                bind_public_client(client.provider, endpoints, bad, client.client_id, client.redirect_uri)
        with self.assertRaises(OAuthDenied):
            bind_public_client(client.provider, object(), caps, client.client_id, client.redirect_uri)
        self.assertEqual(bind_public_client(client.provider, endpoints, caps, client.client_id, client.redirect_uri), client)
