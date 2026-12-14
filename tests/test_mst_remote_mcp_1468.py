import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children

class OutputDirectKeyTests(unittest.TestCase):
    def test_direct_keys(self):
        class Text(str):
            pass
        for key in (Text("x"), 1, "", "x"*129, "\ud800"):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_OBJECT_DENIED"):
                object_children({"type":"object"}, {key:1})
        self.assertEqual(object_children({"type":"object"}, {"x":1}), ())
