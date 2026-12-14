import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, result_envelope
from test_mst_remote_mcp_1284 import response

class ResultEnvelopeStructuredContainerTests(unittest.TestCase):
    def test_exact_optional_structured_container(self):
        self.assertEqual(result_envelope(response({"structuredContent":{}}),3),{"structuredContent":{}})
        self.assertEqual(result_envelope(response({}),3),{})
        for bad in ([],None,False,"",1):
            with self.assertRaisesRegex(ResultDenied,"RESULT_STRUCTURED_REQUIRED"):
                result_envelope(response({"structuredContent":bad}),3)
