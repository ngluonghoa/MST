import unittest
from scripts.mst_remote_mcp_discovery1159 import (
    DiscoveryError, remote_provider, require_provider_url, resource_metadata_urls, resource_issuer,
)


class IncompleteProviderTests(unittest.TestCase):
    def test_missing_identity(self):
        for field in ("name", "resource", "host"):
            p = remote_provider("SSI")
            url = p.resource
            self.assertEqual(require_provider_url(url, p), url)
            object.__delattr__(p, field)
            for call in (lambda: require_provider_url(url, p), lambda: resource_metadata_urls(p),
                         lambda: resource_issuer({}, p)):
                with self.assertRaisesRegex(DiscoveryError, "PROVIDER_ENDPOINT_UNVERIFIED"):
                    call()
