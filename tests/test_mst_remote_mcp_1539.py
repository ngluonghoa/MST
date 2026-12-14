import unittest
from scripts.mst_remote_mcp_output1274 import object_children, OutputDenied

class OutputFieldByteBudgetTests(unittest.TestCase):
    def test_utf8_field_name_limit(self):
        name="é"*64
        self.assertEqual(object_children({"type":"object"},{name:1}),())
        with self.assertRaisesRegex(OutputDenied,"OUTPUT_OBJECT_DENIED"):
            object_children({"type":"object"},{name+"é":1})
        with self.assertRaisesRegex(OutputDenied,"OUTPUT_OBJECT_SHAPE_DENIED"):
            object_children({"type":"object","properties":{name+"é":{"type":"integer"}}},{})
