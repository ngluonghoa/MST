import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, structured_payload

class DirectStructuredErrorTests(unittest.TestCase):
    def test_error_flag_exact_false(self):
        for flag in (True, 0, "false", None):
            with self.assertRaisesRegex(ResultDenied, "RESULT_ERROR_DENIED"):
                structured_payload({"isError":flag,"structuredContent":{}})
        self.assertEqual(structured_payload({"isError":False,"structuredContent":{}}), {})
