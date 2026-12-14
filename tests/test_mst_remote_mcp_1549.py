import unittest
from scripts.mst_remote_mcp_output1274 import object_children, OutputDenied

class AdditionalProjectionBudgetTests(unittest.TestCase):
    def test_unprojected_extra_fields_still_bounded(self):
        schema = {"type":"object", "properties":{"n":{"type":"integer"}}}
        self.assertEqual(object_children(schema, {"n":1,"other":[2]}), (({"type":"integer"},1),))
        for bad in (object(), [0]*251, {"x":"a"*65537}):
            with self.assertRaises(OutputDenied):
                object_children(schema, {"n":1,"other":bad})
