import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, _payload_budget

class NestedPayloadKeyTests(unittest.TestCase):
    def test_direct_nested_key_identity(self):
        class Text(str):
            pass
        _payload_budget({"x":[{"valid":1}]})
        for key in (Text("x"),"\ud800"):
            with self.assertRaisesRegex(OutputDenied,"OUTPUT_PAYLOAD_WIRE_DENIED"):
                _payload_budget({"outer":[{key:1}]})
