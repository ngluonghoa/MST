import unittest
from scripts.mst_remote_mcp_discovery1159 import remote_provider, RemoteProvider, resource_metadata_urls, DiscoveryError

class DirectResourceCandidateTests(unittest.TestCase):
    def test_exact_provider_before_dereference(self):
        p = remote_provider("DNSE")
        class Alias(RemoteProvider):
            pass
        for value in (None, Alias(p.name, p.resource, p.host)):
            with self.assertRaisesRegex(DiscoveryError, "PROVIDER_ENDPOINT_UNVERIFIED"):
                resource_metadata_urls(value)
        self.assertEqual(len(resource_metadata_urls(p)), 2)
