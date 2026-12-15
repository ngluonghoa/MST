import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied
from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, RuntimeReview
class ReviewProviderTests(unittest.TestCase):
    def test_provider_must_match_tool(self):
        tool = ReviewedReadTool("DNSE", "read", "b" * 64)
        self.assertEqual(ObservedRuntime._review_snapshot(RuntimeReview("DNSE", "a" * 64, tool, ()))[0], "DNSE")
        with self.assertRaisesRegex(BindingDenied, "BINDING_REVIEW_IDENTITY_DENIED"):
            ObservedRuntime._review_snapshot(RuntimeReview("VCBS", "a" * 64, tool, ()))
