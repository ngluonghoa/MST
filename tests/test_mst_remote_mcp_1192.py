import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, LegacySession, LegacyCapabilities, initialized_notification, legacy_headers, decode_message

class LegacySessionTests(unittest.TestCase):
    def test_headers_and_notification(self):
        s=LegacySession(LegacyCapabilities("2025-11-25",True,False),"fictional-session")
        self.assertNotIn("fictional-session",repr(s))
        self.assertEqual(legacy_headers(s)["Mcp-Session-Id"],"fictional-session")
        self.assertNotIn("id",decode_message(initialized_notification(s)))
        for bad in ("", "a\r\nb","a"*257):
            with self.assertRaises(RuntimeDenied):LegacySession(s.capabilities,bad)

