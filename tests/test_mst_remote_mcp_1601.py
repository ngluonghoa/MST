import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, initialize_request, initialize_result, LegacySession, LegacyCapabilities


class VersionLookupBudgetTests(unittest.TestCase):
    def test_all_protocol_entrypoints_bound_before_registry(self):
        self.assertTrue(initialize_request(1, "2025-11-25"))
        LegacySession(LegacyCapabilities("2025-11-25", True, False))
        class Registry:
            def __contains__(self, value):
                raise AssertionError("unbounded lookup")
        long = "x" * 65537
        with patch("scripts.mst_remote_mcp_runtime1189._LEGACY_VERSIONS", Registry()):
            for call in (lambda: initialize_request(1, long), lambda: initialize_result(b"{}", 1, long), lambda: LegacySession(LegacyCapabilities(long, True, False))):
                with self.assertRaises(RuntimeDenied):
                    call()
