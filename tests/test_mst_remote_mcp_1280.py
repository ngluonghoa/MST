import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_output1274 import prepare_output, OutputDenied

class OutputSchemaBudgetTests(unittest.TestCase):
    def test_unused_invalid_and_depth(self):
        def check(s):
            b=encode_message(s)
            return prepare_output(b,sha256(b).hexdigest())
        self.assertEqual(check({"type":"object"}),{"type":"object"})
        for child in ({"type":"string","pattern":"x"},{"type":"integer","minimum":False},{"type":"array","items":True},{"type":"object","enum":[{}]}):
            with self.assertRaises(OutputDenied):
                check({"type":"object","properties":{"unused":child}})
        child={"type":"integer"}
        for _ in range(10):
            child={"type":"object","properties":{"x":child}}
        with self.assertRaises(OutputDenied):
            check(child)
