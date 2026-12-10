import unittest

from scripts.mst_remote_mcp_runtime1189 import (LegacySession, LegacyCapabilities, RuntimeDenied,
    legacy_headers, initialized_notification, list_request, ToolInventory)


class LegacySessionConsumptionTests(unittest.TestCase):
    def test_invalid_session_header_and_version_after_construction_denied(self):
        for attr, value in (("session_id", "fixture\r\ninvalid"), ("session_id", "")):
            s = LegacySession(LegacyCapabilities("2025-11-25", True, False), "fixture")
            object.__setattr__(s, attr, value)
            with self.assertRaises(RuntimeDenied):
                legacy_headers(s)
            with self.assertRaises(RuntimeDenied):
                initialized_notification(s)
        s = LegacySession(LegacyCapabilities("2025-11-25", True, False))
        object.__setattr__(s.capabilities, "version", "unsupported")
        with self.assertRaises(RuntimeDenied):
            legacy_headers(s)

    def test_mutable_inventory_protocol_cannot_issue_standalone_list(self):
        s = LegacySession(LegacyCapabilities("2025-11-25", True, True))
        with self.assertRaises(RuntimeDenied):
            list_request(s, 1, ToolInventory())
        stable = LegacySession(LegacyCapabilities("2025-11-25", True, False))
        self.assertIn(b"tools/list", list_request(stable, 1, ToolInventory()))
