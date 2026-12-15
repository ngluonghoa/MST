import unittest
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, discovery_provider, resource_issuer, authorization_metadata, advertised_capabilities,
)
from test_mst_remote_mcp_1233 import raw


class DirectMetadataCardinalityTests(unittest.TestCase):
    def test_all_direct_metadata_entrypoints(self):
        p = discovery_provider("DNSE")
        r, a = raw()
        issuer = resource_issuer(r, p)
        endpoints = authorization_metadata(a, issuer, p)
        self.assertTrue(advertised_capabilities(a, endpoints).authorization_code)
        extras = {str(n): None for n in range(65537)}
        for call, reason in ((lambda: resource_issuer({**r, **extras}, p), "METADATA_OBJECT_REQUIRED"),
                             (lambda: authorization_metadata({**a, **extras}, issuer, p), "METADATA_OBJECT_REQUIRED"),
                             (lambda: advertised_capabilities({**a, **extras}, endpoints), "AUTHORIZATION_CAPABILITY_INVALID")):
            with self.assertRaisesRegex(DiscoveryError, reason):
                call()
