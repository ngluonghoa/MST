import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, remote_provider, resource_metadata_urls, fetch_metadata,
)

class MetadataEncodingBoundaryTests(unittest.TestCase):
    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_exact_identity_encoding_before_read(self, factory):
        class Alias(str):
            pass
        p = remote_provider("DNSE")
        url = resource_metadata_urls(p)[0]
        response = factory.return_value.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json")]
        response.read.return_value = b'{"x":1}'
        for encoding in (Alias("identity"), b"identity", None, "gzip"):
            response.getheader.side_effect = lambda key, default: {"Content-Type": "application/json", "Content-Encoding": encoding}.get(key, default)
            with self.assertRaisesRegex(DiscoveryError, "METADATA_CONTENT_DENIED"):
                fetch_metadata(url, p)
        response.read.assert_not_called()
        response.getheader.side_effect = lambda key, default: {"Content-Type": "application/json", "Content-Encoding": "identity"}.get(key, default)
        self.assertEqual(fetch_metadata(url, p), {"x": 1})
