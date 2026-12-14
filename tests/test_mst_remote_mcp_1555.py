import unittest
from scripts.mst_remote_mcp_runtime1189 import (
    ListedTool, ReviewedReadTool, RuntimeDenied, ToolInventory, require_reviewed_tool,
)


class IncompleteReviewTests(unittest.TestCase):
    def test_missing_review_identity(self):
        inv = ToolInventory((ListedTool("fixture.read", "a"*64),), (), 1, True)
        review = ReviewedReadTool("SSI", "fixture.read", "a"*64)
        self.assertIsNone(require_reviewed_tool(review, "SSI", inv))
        object.__delattr__(review, "name")
        with self.assertRaisesRegex(RuntimeDenied, "REVIEWED_TOOL_INVALID"):
            require_reviewed_tool(review, "SSI", inv)
