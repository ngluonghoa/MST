from scripts.mst_remote_mcp_result1284 import result_envelope, ResultDenied
from scripts.mst_remote_mcp_runtime1189 import encode_message
import unittest

def response(result, rid=3):
    return encode_message({"jsonrpc":"2.0","id":rid,"result":result})

class ResultEnvelopeTests(unittest.TestCase):
    def test_correlated_known_fields_only(self):
        self.assertEqual(result_envelope(response({"structuredContent":{}}),3),{"structuredContent":{}})
        for value in ({"unexpected":"private"}, {"isError":True}, {"isError":1}):
            with self.assertRaises(ResultDenied):
                result_envelope(response(value),3)
        with self.assertRaises(ValueError):
            result_envelope(response({},4),3)
