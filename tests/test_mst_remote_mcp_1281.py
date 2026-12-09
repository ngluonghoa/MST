import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_output1274 import validate_output, OutputDenied

class OutputNestedTests(unittest.TestCase):
    def test_nested_values_and_untyped_budget(self):
        schema={"type":"object","properties":{"rows":{"type":"array","items":{"type":"object","properties":{"v":{"type":"number"}},"required":["v"],"additionalProperties":False}}},"required":["rows"],"additionalProperties":False}
        b=encode_message(schema)
        d=sha256(b).hexdigest()
        validate_output(b,d,{"rows":[{"v":1.5}]})
        for data in ({"rows":[{"v":True}]},{"rows":[{"bad":1}]},{"rows":[{"v":float("nan")}]},{"rows":[{"v":1,"x":2}]}):
            with self.assertRaises(OutputDenied):
                validate_output(b,d,data)
        b=encode_message({"type":"object"})
        v=0
        for _ in range(10):
            v=[v]
        with self.assertRaises(OutputDenied):
            validate_output(b,sha256(b).hexdigest(),{"open":v})
