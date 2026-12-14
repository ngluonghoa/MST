import unittest
from scripts.mst_remote_mcp_result1284 import metadata_presence, ResultDenied

class MetadataSiblingContainerTests(unittest.TestCase):
    def test_presence_requires_valid_sibling_containers(self):
        self.assertTrue(metadata_presence({"_meta":{},"structuredContent":{},"content":[]}))
        self.assertFalse(metadata_presence({"structuredContent":{},"content":[]}))
        for key,diagnostic in (("structuredContent","RESULT_STRUCTURED_REQUIRED"),("content","RESULT_CONTENT_CARDINALITY_UNSUPPORTED")):
            for bad in (None,False,""):
                with self.assertRaisesRegex(ResultDenied,diagnostic):
                    metadata_presence({"_meta":{},key:bad})
                with self.assertRaisesRegex(ResultDenied,diagnostic):
                    metadata_presence({key:bad})
