import unittest
from dataclasses import replace
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, discovery_provider, resource_issuer, authorization_metadata, advertised_capabilities,
)
from test_mst_remote_mcp_1233 import raw


class DetachedEndpointLengthTests(unittest.TestCase):
    def test_each_endpoint_is_length_qualified(self):
        p = discovery_provider("DNSE")
        r, a = raw()
        e = authorization_metadata(a, resource_issuer(r, p), p)
        self.assertTrue(advertised_capabilities(a, e).public_client)
        for field in ("issuer", "authorization_endpoint", "token_endpoint", "registration_endpoint"):
            with self.assertRaisesRegex(DiscoveryError, "AUTHORIZATION_CAPABILITY_INVALID"):
                advertised_capabilities(a, replace(e, **{field: "x" * 2049}))
