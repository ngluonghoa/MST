import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, RemoteProvider, remote_provider, discover_provider,
    resource_metadata_urls, _first_metadata, require_utf8_media_type, fetch_metadata,
)

class MetadataTransportBoundaryTests(unittest.TestCase):
    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_boundary(self, factory):
        p = remote_provider("DNSE")
        url = resource_metadata_urls(p)[0]
        response = factory.return_value.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json")]
        response.getheader.side_effect = lambda key, default: "application/json" if key == "Content-Type" else default
        response.read.return_value = b'{"x":1}'
        for headers in ([("Content-Type", 1)], [("Content-Type",)], [("Content-Type", "application/json"), ["X-Test", "value"]], None):
            response.getheaders.return_value = headers
            with self.assertRaisesRegex(DiscoveryError, "METADATA_CONTENT_DENIED"):
                fetch_metadata(url, p)
        response.read.assert_not_called()
        response.getheaders.return_value = [("Content-Type", "application/json")]
        self.assertEqual(fetch_metadata(url, p), {"x": 1})

