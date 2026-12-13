import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, result_envelope
from test_mst_remote_mcp_1284 import response

class ResultEnvelopeContentTests(unittest.TestCase):
    def test_exact_content_container(self):
        self.assertEqual(result_envelope(response({"content":[]}),3),{"content":[]})
        for bad in ({},None,False,""):
            with self.assertRaisesRegex(ResultDenied,"RESULT_CONTENT_CARDINALITY_UNSUPPORTED"):
                result_envelope(response({"content":bad}),3)
