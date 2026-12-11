import unittest

from scripts.mst_remote_mcp_runtime1189 import ReviewedReadTool, RuntimeDenied


class ReviewedToolExactIdentityTests(unittest.TestCase):
    def test_equal_subclass_name_and_digest_denied(self):
        class Text(str):
            pass

        for name, digest in ((Text("fixture.read"), "a" * 64),
                             ("fixture.read", Text("a" * 64))):
            with self.assertRaises(RuntimeDenied):
                ReviewedReadTool("DNSE", name, digest)
        self.assertEqual(ReviewedReadTool("DNSE", "fixture.read", "a" * 64).name, "fixture.read")
