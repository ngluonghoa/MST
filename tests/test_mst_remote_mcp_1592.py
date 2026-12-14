import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_discovery1159 import DiscoveryError, remote_provider


class ProviderNameLookupBudgetTests(unittest.TestCase):
    def test_oversized_name_never_hashes_into_registry(self):
        self.assertEqual(remote_provider("DNSE").name, "DNSE")
        class Registry(dict):
            def __contains__(self, key):
                raise AssertionError("registry lookup before length qualification")
        with patch("scripts.mst_remote_mcp_discovery1159._PROVIDERS", Registry({"DNSE": ("x", "y")})):
            with self.assertRaisesRegex(DiscoveryError, "PROVIDER_ENDPOINT_UNVERIFIED"):
                remote_provider("x" * 65537)
