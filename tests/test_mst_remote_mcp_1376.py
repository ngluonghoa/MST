import unittest

from scripts.mst_remote_mcp_runtime1189 import RuntimeDenied, initialize_result
from test_mst_remote_mcp_1191 import init_reply


class LegacyToolsCapabilityTests(unittest.TestCase):
    def test_absent_capability_is_distinct_from_malformed_null(self):
        v = "2025-11-25"
        self.assertFalse(initialize_result(init_reply(caps={}), 1, v).tools_supported)
        self.assertTrue(initialize_result(init_reply(caps={"tools": {}}), 1, v).tools_supported)
        with self.assertRaisesRegex(RuntimeDenied, "INITIALIZE_INVALID"):
            initialize_result(init_reply(caps={"tools": None}), 1, v)
