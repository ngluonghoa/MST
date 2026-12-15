import unittest
from scripts.mst_remote_mcp_binding1294 import BindingDenied
from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool
from scripts.mst_remote_mcp_session1254 import ObservedRuntime, RuntimeReview
class ReviewSnapshotTests(unittest.TestCase):
    def test_omitted_output_identity(self):
        review = RuntimeReview("DNSE", "a" * 64, ReviewedReadTool("DNSE", "read", "b" * 64), ())
        self.assertIsNone(ObservedRuntime._review_snapshot(review)[-1])
        object.__delattr__(review, "output_schema_sha256")
        with self.assertRaisesRegex(BindingDenied, "BINDING_REVIEW_IDENTITY_DENIED"):
            ObservedRuntime._review_snapshot(review)
