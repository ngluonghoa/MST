import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_property_policy, SchemaDenied

class SchemaPropertyPolicyTests(unittest.TestCase):
    def test_open_closed_and_unsupported_policy(self):
        r=ArgumentRule("symbol","string",("FIXTURE",))
        require_property_policy({},(r,))
        require_property_policy({"properties":{"symbol":{}},"additionalProperties":False},(r,))
        for schema in ({"additionalProperties":False},{"additionalProperties":{}},{"additionalProperties":1}):
            with self.assertRaises(SchemaDenied):
                require_property_policy(schema,(r,))
