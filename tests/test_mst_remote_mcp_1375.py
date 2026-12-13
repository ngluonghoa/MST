import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, initialize_request, initialize_result
from test_mst_remote_mcp_1191 import init_reply


class LegacyVersionTypeTests(unittest.TestCase):
    def test_equal_text_alias_is_not_protocol_identity(self):
        class VersionAlias(str):
            pass

        version = VersionAlias("2025-11-25")
        with self.assertRaisesRegex(RuntimeDenied, "PROTOCOL_VERSION_UNVERIFIED"):
            initialize_request(1, version)
        with self.assertRaisesRegex(RuntimeDenied, "PROTOCOL_VERSION_UNVERIFIED"):
            initialize_result(init_reply(), 1, version)
        self.assertTrue(initialize_result(init_reply(), 1, "2025-11-25").tools_supported)
