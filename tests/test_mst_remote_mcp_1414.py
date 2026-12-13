import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_required, SchemaDenied

class DirectRequiredIdentityTests(unittest.TestCase):
    def test_exact_required_container_and_names(self):
        class DictAlias(dict):
            pass
        class ListAlias(list):
            pass
        class TextAlias(str):
            pass
        rules = (ArgumentRule("symbol", "string", ("FIXTURE",)),)
        for schema in (None, DictAlias(required=["symbol"]), {"required": ListAlias(["symbol"])},
                       {"required": [TextAlias("symbol")]}):
            with self.assertRaisesRegex(SchemaDenied, "SCHEMA_REQUIRED_DENIED"):
                require_required(schema, rules)
        require_required({"required": ["symbol"]}, rules)
