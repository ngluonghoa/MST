import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, RemoteProvider, remote_provider, discover_provider,
    resource_metadata_urls, _first_metadata, require_utf8_media_type, fetch_metadata,
)

class MediaPolicyIdentityTests(unittest.TestCase):
    def test_allowlist_is_bounded_and_canonical(self):
        for allowed in (("application/json", "application/json"), ("application/json", "bad"), ("application/json", "TEXT/plain"), ("application/json", "text/plain; charset=utf-8")):
            with self.assertRaisesRegex(DiscoveryError, "MEDIA_TYPE_DENIED"):
                require_utf8_media_type("application/json", allowed)
        self.assertEqual(require_utf8_media_type("application/json", ("application/json",)), "application/json")

