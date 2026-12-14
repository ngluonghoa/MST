import unittest
from scripts.mst_remote_mcp_output1274 import OutputDenied, object_children, array_children

class OutputContainerEnumTests(unittest.TestCase):
    def test_unsupported_container_enum(self):
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_ENUM_DENIED"):
            object_children({"type":"object","enum":[{}]}, {})
        with self.assertRaisesRegex(OutputDenied, "OUTPUT_ENUM_DENIED"):
            array_children({"type":"array","items":{"type":"integer"},"enum":[[]]}, [])
        self.assertEqual(array_children({"type":"array","items":{"type":"integer"}}, []), ())
