import unittest
from scripts.mst_remote_mcp_output1274 import scalar_constraints, OutputDenied

class OutputConstraintTests(unittest.TestCase):
    def test_bounds_and_enum(self):
        scalar_constraints({"type":"string","minLength":2,"maxLength":3,"enum":["ab"]},"ab")
        scalar_constraints({"type":"number","minimum":1,"maximum":2.5},2.5)
        for schema,v in (({"type":"string","minLength":2},"a"),({"type":"integer","maximum":1},2),({"type":"integer","enum":[True]},1),({"type":"string","enum":["a"]},"b"),({"type":"number","minimum":True},2),({"type":"string","maxLength":-1},""),({"type":"integer","enum":[1,1]},1)):
            with self.assertRaises(OutputDenied):
                scalar_constraints(schema,v)
