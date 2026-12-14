import unittest
from scripts.mst_remote_mcp_result1284 import content_block, ResultDenied

class ContentSiblingContainerTests(unittest.TestCase):
    def test_no_content_return_from_malformed_sibling(self):
        block={"type":"text","text":"{}"}
        self.assertEqual(content_block({"content":[block],"structuredContent":{},"_meta":{}}),block)
        for key,diagnostic in (("_meta","RESULT_METADATA_UNSUPPORTED"),("structuredContent","RESULT_STRUCTURED_REQUIRED")):
            for bad in (None,False,[]):
                with self.assertRaisesRegex(ResultDenied,diagnostic):
                    content_block({"content":[block],key:bad})
                with self.assertRaisesRegex(ResultDenied,diagnostic):
                    content_block({key:bad})
