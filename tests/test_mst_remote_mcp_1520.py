import unittest
from scripts.mst_remote_mcp_result1284 import ResultDenied, result_envelope
from test_mst_remote_mcp_1284 import response

class ResultEnvelopeMetadataTests(unittest.TestCase):
    def test_exact_metadata_container(self):
        self.assertEqual(result_envelope(response({"_meta":{}}),3),{"_meta":{}})
        for bad in ([],None,False,""):
            with self.assertRaisesRegex(ResultDenied,"RESULT_METADATA_UNSUPPORTED"):
                result_envelope(response({"_meta":bad}),3)
