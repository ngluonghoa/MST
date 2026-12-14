import unittest
from unittest.mock import Mock, patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, fetch_metadata, discovery_provider, resource_metadata_urls

class DiscoveryAggregateHeaderTests(unittest.TestCase):
    def test_aggregate_header_limit_before_body(self):
        provider = discovery_provider("SSI")
        response = Mock(status=200)
        response.getheaders.return_value = [("x", "a"*4096)]*16
        with patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection") as factory:
            factory.return_value.getresponse.return_value = response
            with self.assertRaisesRegex(DiscoveryError, "METADATA_CONTENT_DENIED"):
                fetch_metadata(resource_metadata_urls(provider)[0], provider)
        response.read.assert_not_called()
        response.getheader.assert_not_called()
