import unittest
from scripts.mst_remote_mcp_output1274 import output_kind, scalar_matches, OutputDenied

class OutputScalarTests(unittest.TestCase):
    def test_strict_scalar_and_unsupported_keywords(self):
        for kind,value in (("string","abc"),("integer",2),("number",2.5),("number",2),("boolean",True),("null",None)):
            self.assertEqual(output_kind({"type":kind}),kind)
            self.assertTrue(scalar_matches(kind,value))
        for kind,value in (("integer",True),("number",False),("integer",1.0),("number",float("inf")),("string",1)):
            self.assertFalse(scalar_matches(kind,value))
        for schema in ({"type":"string","pattern":"x"},{"type":["string","null"]},{"type":"object","$ref":"x"},{"type":"number","format":"x"}):
            with self.assertRaises(OutputDenied):
                output_kind(schema)
