import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, RemoteProvider, remote_provider, resource_metadata_urls, fetch_metadata

class MetadataHeaderNameTests(unittest.TestCase):
    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_malformed_header_names(self, factory):
        p = remote_provider("SSI")
        url = resource_metadata_urls(p)[0]
        response = factory.return_value.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json")]
        response.getheader.side_effect = lambda key, default: "application/json" if key == "Content-Type" else default
        response.read.return_value = b'{"x":1}'
        for name in ("", "Content Type", "X-\r\nBad", "x"*65):
            response.getheaders.return_value = [("Content-Type", "application/json"), (name, "ok")]
            with self.assertRaisesRegex(DiscoveryError, "METADATA_CONTENT_DENIED"):
                fetch_metadata(url, p)
        response.read.assert_not_called()
        response.getheaders.return_value = [("Content-Type", "application/json"), ("X-Fixture", "ok")]
        self.assertEqual(fetch_metadata(url, p), {"x":1})
