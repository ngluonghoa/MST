import unittest
from scripts.mst_remote_mcp_result1284 import structured_payload, ResultDenied

class DirectStructuredResultTests(unittest.TestCase):
    def test_exact_result_record_before_access(self):
        class Alias(dict):
            pass
        class Key(str):
            pass
        for value in (None, Alias(structuredContent={}), {Key("structuredContent"): {}}):
            with self.assertRaisesRegex(ResultDenied, "RESULT_STRUCTURED_REQUIRED"):
                structured_payload(value)
        self.assertEqual(structured_payload({"structuredContent": {"x": 1}}), {"x": 1})
