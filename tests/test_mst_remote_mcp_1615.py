import unittest
from hashlib import sha256
from scripts.mst_remote_mcp_runtime1189 import encode_message
from scripts.mst_remote_mcp_schema1264 import SchemaDenied, load_reviewed_schema, require_property_types


class SchemaAnnotationByteTests(unittest.TestCase):
    def test_root_and_property_annotations_share_byte_bound(self):
        good = encode_message({"type": "object", "title": "é" * 2048})
        self.assertEqual(load_reviewed_schema(good, sha256(good).hexdigest())["title"], "é" * 2048)
        bad = encode_message({"type": "object", "title": "é" * 2049})
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_ANNOTATION_DENIED"):
            load_reviewed_schema(bad, sha256(bad).hexdigest())
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_ANNOTATION_DENIED"):
            require_property_types({"properties": {"symbol": {"type": "string", "description": "é" * 2049}}}, ())
