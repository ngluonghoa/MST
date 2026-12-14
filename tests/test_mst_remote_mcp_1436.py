import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, RemoteProvider, remote_provider, discover_provider,
    resource_metadata_urls, _first_metadata, require_utf8_media_type, fetch_metadata,
)

class DiscoveryReaderKeyTests(unittest.TestCase):
    def test_nonexact_metadata_keys_denied_before_lookup(self):
        class Key(str):
            pass
        p = remote_provider("DNSE")
        with self.assertRaisesRegex(DiscoveryError, "METADATA_OBJECT_REQUIRED"):
            _first_metadata(resource_metadata_urls(p), p, lambda u, p: {Key("resource"): p.resource})
        self.assertEqual(_first_metadata(resource_metadata_urls(p), p, lambda u, p: {"x": 1}), {"x": 1})

