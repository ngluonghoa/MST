import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_property_policy, SchemaDenied

class DirectPropertyPolicyTests(unittest.TestCase):
    def test_no_coercive_property_map_or_invalid_rules(self):
        class Alias(dict):
            pass
        class Key(str):
            pass
        r = ArgumentRule("symbol", "string", ("FIXTURE",))
        for props in (["symbol"], Alias(symbol={}), {Key("symbol"): {}}):
            with self.assertRaisesRegex(SchemaDenied, "SCHEMA_ADDITIONAL_PROPERTIES_DENIED"):
                require_property_policy({"properties": props, "additionalProperties": False}, (r,))
        with self.assertRaisesRegex(SchemaDenied, "SCHEMA_RULES_DENIED"):
            require_property_policy({}, (r, r))
        require_property_policy({"properties": {"symbol": {}}, "additionalProperties": False}, (r,))
