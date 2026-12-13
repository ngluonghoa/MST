import unittest
from scripts.mst_remote_mcp_output1274 import object_children, OutputDenied

class DirectOutputObjectShapeTests(unittest.TestCase):
    def test_exact_properties_and_required_fields(self):
        class DictAlias(dict):
            pass
        class ListAlias(list):
            pass
        class TextAlias(str):
            pass
        good = {"type": "object", "properties": {"x": {"type": "integer"}}, "required": ["x"]}
        self.assertEqual(object_children(good, {"x": 1}), (({"type": "integer"}, 1),))
        for field, value in (("properties", DictAlias(good["properties"])), ("properties", {TextAlias("x"): {"type": "integer"}}),
                             ("required", ListAlias(["x"])), ("required", [TextAlias("x")])):
            with self.assertRaisesRegex(OutputDenied, "OUTPUT_OBJECT_SHAPE_DENIED"):
                object_children(dict(good, **{field: value}), {"x": 1})
