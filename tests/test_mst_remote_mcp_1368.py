import unittest

from scripts.mst_remote_mcp_discovery1159 import advertised_capabilities, AuthorizationMetadata, DiscoveryError


class AdvertisedCapabilityNullTests(unittest.TestCase):
    def test_null_capability_is_invalid_not_absent(self):
        e = AuthorizationMetadata("https://example.test", "https://example.test/a",
                                  "https://example.test/t", None)
        for key in ("grant_types_supported", "response_types_supported",
                    "code_challenge_methods_supported", "token_endpoint_auth_methods_supported"):
            with self.assertRaises(DiscoveryError):
                advertised_capabilities({key: None}, e)
        self.assertFalse(advertised_capabilities({}, e).refresh_token)
