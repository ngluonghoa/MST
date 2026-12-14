import unittest
from scripts.mst_remote_mcp_runtime1189 import LegacySession, LegacyCapabilities, RuntimeDenied, legacy_headers


class MissingLegacyIdentityTests(unittest.TestCase):
    def test_missing_session_identity_is_not_anonymous_default(self):
        caps = LegacyCapabilities("2025-11-25", True, False)
        self.assertNotIn("Mcp-Session-Id", legacy_headers(LegacySession(caps)))
        state = LegacySession(caps, "fictional-session")
        self.assertEqual(legacy_headers(state)["Mcp-Session-Id"], "fictional-session")
        object.__delattr__(state, "session_id")
        with self.assertRaisesRegex(RuntimeDenied, "SESSION_INVALID"):
            legacy_headers(state)
