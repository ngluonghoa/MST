import unittest

from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider, require_provider_url, RemoteProvider


class ProviderPinConsumptionTests(unittest.TestCase):
    def test_public_handle_cannot_rewrite_registry_or_host_policy(self):
        for name in ("SSI", "DNSE", "VCBS"):
            original = remote_provider(name)
            handle = remote_provider(name)
            object.__setattr__(handle, "host", "example.invalid")
            object.__setattr__(handle, "resource", "https://example.invalid/mcp")
            self.assertEqual(remote_provider(name), original)
            self.assertIsNot(remote_provider(name), original)
            with self.assertRaises(DiscoveryError):
                require_provider_url(handle.resource, handle)
            self.assertEqual(require_provider_url(original.resource, original), original.resource)

    def test_fabricated_provider_and_wrong_name_type_denied(self):
        with self.assertRaises(DiscoveryError):
            require_provider_url("https://example.invalid/mcp",
                                 RemoteProvider("SSI", "https://example.invalid/mcp", "example.invalid"))
        with self.assertRaises(DiscoveryError):
            remote_provider([])
