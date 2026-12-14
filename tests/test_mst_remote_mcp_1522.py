import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, structured_payload, content_block, metadata_presence

class DirectResultVocabularyTests(unittest.TestCase):
    def test_unknown_and_oversized_fields_denied(self):
        good={"structuredContent":{},"_meta":{}}
        self.assertEqual(structured_payload(good),{})
        self.assertIsNone(content_block(good))
        self.assertTrue(metadata_presence(good))
        for bad in ({"structuredContent":{},"unknown":1},
                    {"structuredContent":{},**{str(i):i for i in range(1000)}}):
            for fn in (structured_payload,content_block,metadata_presence):
                with self.assertRaises(ResultDenied):
                    fn(bad)
