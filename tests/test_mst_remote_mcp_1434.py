import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, RemoteProvider, remote_provider, discover_provider,
    resource_metadata_urls, _first_metadata, require_utf8_media_type, fetch_metadata,
)

class DiscoveryProviderIdentityTests(unittest.TestCase):
    def test_unknown_coercive_name_never_compared_or_emitted(self):
        class Alias(str):
            def __eq__(self, other):
                raise AssertionError("coercive comparison")
        def reader(*args):
            self.fail("reader must not run")
        for name in (Alias("DNSE"), [], None):
            result = discover_provider(name, reader)
            self.assertEqual(result["provider"], "UNKNOWN")
            self.assertEqual(result["status"], "HOLD")
            self.assertFalse(result["authenticated"])

