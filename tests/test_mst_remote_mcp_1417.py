import unittest
from scripts.mst_remote_mcp_schema1264 import require_property_types, SchemaDenied

class DirectInputAnnotationTests(unittest.TestCase):
    def test_exact_annotation_unicode(self):
        class Alias(str):
            pass
        for text in (Alias("fixture"), chr(0xD800)):
            with self.assertRaisesRegex(SchemaDenied, "SCHEMA_ANNOTATION_DENIED"):
                require_property_types({"properties": {"x": {"type": "string", "title": text}}}, ())
        require_property_types({"properties": {"x": {"type": "string", "title": "fixture"}}}, ())
