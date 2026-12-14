import unittest
from scripts.mst_remote_mcp_result1284 import structured_payload, ResultDenied

class StructuredSiblingContainerTests(unittest.TestCase):
    def test_malformed_siblings_do_not_yield_data(self):
        self.assertEqual(structured_payload({"structuredContent":{"n":1},"_meta":{},"content":[]}), {"n":1})
        for key, diagnostic in (("_meta","RESULT_METADATA_UNSUPPORTED"),("content","RESULT_CONTENT_CARDINALITY_UNSUPPORTED")):
            for bad in (None,False,""):
                with self.assertRaisesRegex(ResultDenied, diagnostic):
                    structured_payload({"structuredContent":{"n":1},key:bad})
