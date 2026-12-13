import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, RemoteProvider, remote_provider, discover_provider,
    resource_metadata_urls, _first_metadata, require_utf8_media_type, fetch_metadata,
)

class DiscoveryIssuerIdentityTests(unittest.TestCase):
    def test_coercive_issuer_not_compared(self):
        class Alias(str):
            def __eq__(self, other):
                raise AssertionError("coercive comparison")
        p = remote_provider("DNSE")
        issuer = "https://" + p.host
        def reader(url, provider):
            if "oauth-protected-resource" in url:
                return {"resource": p.resource, "authorization_servers": [issuer]}
            return {"issuer": Alias(issuer)}
        result = discover_provider("DNSE", reader)
        self.assertEqual(result["status"], "HOLD")
        self.assertEqual(result["issuer_mismatch_category"], "OTHER_OR_MISSING")
        self.assertEqual(result["reason"], "ISSUER_IDENTITY_MISMATCH")

