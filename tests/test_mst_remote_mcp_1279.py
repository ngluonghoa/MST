import unittest
from scripts.mst_remote_mcp_output1274 import array_children, OutputDenied

class OutputArrayTests(unittest.TestCase):
    def test_items_and_cardinality(self):
        s={"type":"array","items":{"type":"integer"},"minItems":1,"maxItems":2}
        self.assertEqual(array_children(s,[1,2]),(({"type":"integer"},1),({"type":"integer"},2)))
        for v in ([],[1,2,3],{},list(range(251))):
            with self.assertRaises(OutputDenied):
                array_children(s,v)
        for bad in ({"type":"array"},{"type":"array","items":[]},{"type":"array","items":{},"maxItems":True}):
            with self.assertRaises(OutputDenied):
                array_children(bad,[])
