import unittest
from scripts.mst_remote_mcp_discovery1159 import (
    AuthorizationMetadata, DiscoveryError, advertised_capabilities,
)


class IncompleteEndpointsTests(unittest.TestCase):
    def test_missing_endpoint_fields(self):
        for field in ("issuer", "authorization_endpoint", "token_endpoint", "registration_endpoint"):
            endpoints = AuthorizationMetadata("https://fixture.test", "https://fixture.test/auth",
                                              "https://fixture.test/token", None)
            self.assertFalse(advertised_capabilities({}, endpoints).authorization_code)
            object.__delattr__(endpoints, field)
            with self.assertRaisesRegex(DiscoveryError, "AUTHORIZATION_CAPABILITY_INVALID"):
                advertised_capabilities({}, endpoints)
