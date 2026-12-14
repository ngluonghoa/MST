import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children


class DirectObjectBudgetTests(unittest.TestCase):
    def test_declared_children_share_budget(self):
        child = {"type":"string"}
        schema = {"type":"object","properties":{"a":child,"b":child},"additionalProperties":False}
        self.assertEqual(object_children(schema, {"a":"x","b":"y"}), ((child,"x"),(child,"y")))
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_PAYLOAD_WIRE_DENIED"):
            object_children(schema, {"a":"x"*40000,"b":"y"*40000})
