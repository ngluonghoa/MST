import unittest
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider, resource_issuer


class ResourceMetadataWireTests(unittest.TestCase):
    def test_unknown_fields_cannot_bypass_direct_wire_bounds(self):
        p = remote_provider("SSI")
        issuer = "https://" + p.host
        valid = {"resource": p.resource, "authorization_servers": [issuer]}
        self.assertEqual(resource_issuer(valid, p), issuer)
        for extra in ({"nested": {False: 1}}, {"value": "é" * 12000}):
            with self.assertRaises(DiscoveryError):
                resource_issuer(dict(valid, extension=extra), p)
