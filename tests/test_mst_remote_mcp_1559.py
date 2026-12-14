import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, content_block


class DirectContentProjectionTests(unittest.TestCase):
    def test_invalid_block_never_projected(self):
        valid = {"type":"text", "text":"{}"}
        self.assertEqual(content_block({"content":[valid]}), valid)
        for block in ({"type":"image", "data":"fixture"}, {"type":"text", "text":""},
                      {"type":"text", "text":"{}","annotations":{}},
                      {"type":"text", "text":chr(0xd800)}):
            with self.assertRaises(ResultDenied):
                content_block({"content":[block]})
