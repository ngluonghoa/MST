import unittest
from scripts.mst_remote_mcp_schema1264 import SchemaDenied, require_required, require_property_policy


class DirectSchemaWireTests(unittest.TestCase):
    def test_direct_rule_checks_reject_non_wire_schema(self):
        for check in (require_required, require_property_policy):
            check({"type": "object"}, ())
            for invalid in ({"extension": {1: "bad"}}, {"description": "é" * 12000}):
                with self.assertRaises(SchemaDenied):
                    check(invalid, ())
