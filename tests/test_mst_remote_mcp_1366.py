import unittest

from scripts.mst_remote_mcp_discovery1159 import resource_issuer, discovery_provider, DiscoveryError


class ResourceMetadataIdentityTests(unittest.TestCase):
    def test_equal_subclass_resource_and_nonobject_denied(self):
        class Text(str):
            pass

        p = discovery_provider("DNSE")
        issuer = "https://mcp.dnse.com.vn"
        for bad in ([], {"resource": Text(p.resource), "authorization_servers": [issuer]}):
            with self.assertRaises(DiscoveryError):
                resource_issuer(bad, p)
        self.assertEqual(resource_issuer({"resource": p.resource, "authorization_servers": [issuer]}, p), issuer)
