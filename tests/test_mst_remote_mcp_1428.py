import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_discovery1159 import AuthorizationMetadata, advertised_capabilities, DiscoveryError

class DirectCapabilityEndpointTests(unittest.TestCase):
    def test_registration_inference_requires_exact_endpoint_fields(self):
        class Text(str):
            pass
        e = AuthorizationMetadata("https://example.test", "https://example.test/a", "https://example.test/t", None)
        for bad in (replace(e, registration_endpoint=False), replace(e, registration_endpoint=""),
                    replace(e, registration_endpoint=Text("https://example.test/r")), replace(e, issuer=None)):
            with self.assertRaisesRegex(DiscoveryError, "AUTHORIZATION_CAPABILITY_INVALID"):
                advertised_capabilities({}, bad)
        self.assertFalse(advertised_capabilities({}, e).dynamic_registration)
        self.assertTrue(advertised_capabilities({}, replace(e, registration_endpoint="https://example.test/r")).dynamic_registration)
