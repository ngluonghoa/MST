import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    RuntimeDenied, LegacyCapabilities, LegacySession, ToolInventory,
    ArgumentRule, ReadCallIntent, encode_message, decode_message, append_page, read_result,
)
from test_mst_remote_mcp_1193 import tools_reply

class ArgumentAllowlistUniquenessTests(unittest.TestCase):
    def test_duplicate_members_denied(self):
        for kind, values in (("string", ("FPT","FPT")), ("integer", (1,1))):
            with self.assertRaisesRegex(RuntimeDenied, "ARGUMENT_RULE_INVALID"):
                ArgumentRule("fixture", kind, values)
        self.assertEqual(ArgumentRule("fixture", "integer", (1,2)).allowed, (1,2))
