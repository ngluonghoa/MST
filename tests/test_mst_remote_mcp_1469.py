import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children

class OutputPropertyChildTests(unittest.TestCase):
    def test_invalid_child_before_projection(self):
        for child in ([], {"type":"unknown"}, {"type":"string","pattern":"x"}):
            with self.assertRaises(OutputDenied):
                object_children({"type":"object","properties":{"x":child}}, {"x":"x"})
        child = {"type":"string"}
        self.assertEqual(object_children({"type":"object","properties":{"x":child}}, {"x":"x"}), ((child,"x"),))
