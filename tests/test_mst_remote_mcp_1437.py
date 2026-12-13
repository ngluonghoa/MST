import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, RemoteProvider, remote_provider, discover_provider,
    resource_metadata_urls, _first_metadata, require_utf8_media_type, fetch_metadata,
)

class DiscoveryFallbackBoundaryTests(unittest.TestCase):
    def test_invalid_later_candidate_prevents_any_reader(self):
        p = remote_provider("DNSE")
        seen = []
        def reader(url, provider):
            seen.append(url)
            return {"x": 1}
        for urls in ((resource_metadata_urls(p)[0], "https://example.invalid/"), (), list(resource_metadata_urls(p))):
            with self.assertRaisesRegex(DiscoveryError, "URL_DENIED"):
                _first_metadata(urls, p, reader)
        self.assertEqual(seen, [])
        self.assertEqual(_first_metadata(resource_metadata_urls(p), p, reader), {"x": 1})

