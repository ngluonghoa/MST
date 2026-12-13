import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    RuntimeDenied, LegacyCapabilities, LegacySession, ToolInventory,
    ArgumentRule, ReadCallIntent, encode_message, decode_message, append_page, read_result,
)
from test_mst_remote_mcp_1193 import tools_reply

class CapabilityConsistencyTests(unittest.TestCase):
    def test_list_changed_requires_tools_support(self):
        with self.assertRaisesRegex(RuntimeDenied, "SESSION_INVALID"):
            LegacySession(LegacyCapabilities("2025-11-25", False, True))
        self.assertFalse(LegacySession(LegacyCapabilities("2025-11-25", False, False)).capabilities.tools_supported)
