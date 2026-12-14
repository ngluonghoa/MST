import unittest
from scripts.mst_remote_mcp_result1284 import content_block, ResultDenied

class DirectContentErrorTests(unittest.TestCase):
    def test_error_precedes_content_projection(self):
        block={"type":"text","text":"{}"}
        self.assertEqual(content_block({"isError":False,"content":[block]}),block)
        for bad in (True,1,None):
            with self.assertRaisesRegex(ResultDenied,"RESULT_ERROR_DENIED"):
                content_block({"isError":bad,"content":[block]})
