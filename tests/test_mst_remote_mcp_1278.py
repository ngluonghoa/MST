import unittest
from scripts.mst_remote_mcp_output1274 import object_children, OutputDenied

class OutputObjectTests(unittest.TestCase):
    def test_required_closed_and_open_objects(self):
        schema={"type":"object","properties":{"x":{"type":"integer"}},"required":["x"],"additionalProperties":False}
        self.assertEqual(object_children(schema,{"x":1}),(({"type":"integer"},1),))
        for v in ({},{"x":1,"y":2},[]):
            with self.assertRaises(OutputDenied):
                object_children(schema,v)
        self.assertEqual(object_children({"type":"object"},{"untyped":1}),())
        for bad in ({"required":["x","x"]},{"required":True},{"additionalProperties":{}},{"properties":[]}):
            with self.assertRaises(OutputDenied):
                object_children(dict(bad,type="object"),{})
