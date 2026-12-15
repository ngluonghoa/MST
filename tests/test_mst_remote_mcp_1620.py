import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied, tool_snapshot
from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool


class IncompleteReviewedToolTests(unittest.TestCase):
    def test_missing_identity_cannot_escape_binding_diagnostic(self):
        for missing in ("provider", "name", "schema_sha256"):
            tool = ReviewedReadTool("DNSE", "read", "a" * 64)
            self.assertEqual(tool_snapshot(tool)[1], "read")
            object.__delattr__(tool, missing)
            with self.assertRaisesRegex(BindingDenied, "BINDING_TOOL_DENIED"):
                tool_snapshot(tool)
