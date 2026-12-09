import unittest
from scripts.mst_remote_mcp_result1284 import content_block, ResultDenied

class ContentCardinalityTests(unittest.TestCase):
    def test_absence_is_not_empty_or_multiple(self):
        self.assertIsNone(content_block({}))
        block={"type":"text","text":"{}"}
        self.assertEqual(content_block({"content":[block]}),block)
        for value in (None, {}, [], [block,block], ["raw"]):
            with self.assertRaises(ResultDenied):
                content_block({"content":value})
