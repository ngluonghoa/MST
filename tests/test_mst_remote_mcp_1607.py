import unittest
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, AuthorizationMetadata, advertised_capabilities,
)


class CapabilityMetadataWireTests(unittest.TestCase):
    def test_direct_unadvertised_fields_stay_in_json_domain(self):
        p = "https://mcp.ssi.com.vn"
        endpoints = AuthorizationMetadata(p, p + "/authorize", p + "/token", None)
        self.assertFalse(advertised_capabilities({}, endpoints).authorization_code)
        for extra in ({"bad": float("nan")}, "é" * 12000):
            with self.assertRaises(DiscoveryError):
                advertised_capabilities({"unknown": extra}, endpoints)
