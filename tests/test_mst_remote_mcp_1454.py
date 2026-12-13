import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, RemoteProvider, remote_provider, resource_metadata_urls, fetch_metadata

class ExactMetadataProviderTests(unittest.TestCase):
    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_subclass_cannot_execute_comparison(self, factory):
        class Alias(RemoteProvider):
            def __eq__(self, other):
                raise AssertionError("untrusted comparison")
            def __ne__(self, other):
                raise AssertionError("untrusted comparison")
        p = remote_provider("SSI")
        with self.assertRaisesRegex(DiscoveryError, "PROVIDER_ENDPOINT_UNVERIFIED"):
            fetch_metadata(resource_metadata_urls(p)[0], Alias(**vars(p)))
        factory.assert_not_called()
