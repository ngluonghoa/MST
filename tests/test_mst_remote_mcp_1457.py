import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, RemoteProvider, remote_provider, resource_metadata_urls, fetch_metadata

class MetadataBodyTypeTests(unittest.TestCase):
    @patch("scripts.mst_remote_mcp_discovery1159.http.client.HTTPSConnection")
    def test_length_never_invokes_body_alias(self, factory):
        p = remote_provider("SSI")
        url = resource_metadata_urls(p)[0]
        response = factory.return_value.getresponse.return_value
        response.status = 200
        response.getheaders.return_value = [("Content-Type", "application/json")]
        response.getheader.side_effect = lambda key, default: "application/json" if key == "Content-Type" else default
        response.read.return_value = b'{"x":1}'
        class Alias(bytes):
            def __len__(self):
                raise AssertionError("untrusted length")
        response.getheader.side_effect = lambda key, default: {"Content-Type": "application/json", "Content-Length": "7"}.get(key, default)
        response.read.return_value = Alias(b'{"x":1}')
        with self.assertRaisesRegex(DiscoveryError, "METADATA_SIZE_DENIED"):
            fetch_metadata(url, p)
        response.read.return_value = b'{"x":1}'
        self.assertEqual(fetch_metadata(url, p), {"x":1})
