import unittest
from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_output1274 import output_rows, OutputDenied

def listing(output=None, absent=False):
    tool={"name":"fixture.read","inputSchema":{"type":"object"}}
    if not absent:
        tool["outputSchema"]=output
    return encode_message({"jsonrpc":"2.0","id":2,"result":{"tools":[tool]}})

class OutputCaptureTests(unittest.TestCase):
    def test_exact_capture_and_absence(self):
        schema={"type":"object","properties":{"fixture":{"type":"integer"}}}
        self.assertEqual(output_rows(listing(schema),2),(("fixture.read",encode_message(schema)),))
        self.assertEqual(output_rows(listing(absent=True),2),(("fixture.read",None),))
        for bad in (None,True,{"type":"array"}):
            with self.assertRaises(OutputDenied):
                output_rows(listing(bad),2)
        with self.assertRaises(ValueError):
            output_rows(listing(schema),3)
