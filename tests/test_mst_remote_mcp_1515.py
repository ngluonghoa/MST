import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children

class OptionalOutputPropertyTests(unittest.TestCase):
    def test_absent_declared_schema_is_still_qualified(self):
        self.assertEqual(object_children({"type":"object","properties":{"x":{"type":"string"}}},{}),())
        for bad in ([],{"type":"unknown"},{"type":"string","pattern":"x"}):
            with self.assertRaises(OutputDenied):
                object_children({"type":"object","properties":{"x":bad}}, {})
