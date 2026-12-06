import unittest

from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, advertised_capabilities, AuthorizationMetadata,
)

class AdvertisedCapabilitiesTests(unittest.TestCase):
    def test_explicit_not_inferred(self):
        e = AuthorizationMetadata("https://example.test","https://example.test/a",
                                  "https://example.test/t","https://example.test/r")
        c = advertised_capabilities({},e)
        self.assertTrue(c.dynamic_registration)
        self.assertFalse(c.refresh_token)
        self.assertFalse(c.pkce_s256)
        d = {"grant_types_supported":["authorization_code","refresh_token"],
             "response_types_supported":["code"],"code_challenge_methods_supported":["S256"],
             "token_endpoint_auth_methods_supported":["none"]}
        self.assertTrue(all(vars(advertised_capabilities(d,e)).values()))
        with self.assertRaises(DiscoveryError):
            advertised_capabilities(dict(d,grant_types_supported="refresh_token"),e)

