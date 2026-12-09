import unittest
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import require_required, SchemaDenied

class SchemaRequiredTests(unittest.TestCase):
    def test_required_and_unique_rules(self):
        r=ArgumentRule("symbol","string",("FIXTURE",))
        require_required({"required":["symbol"]},(r,))
        for schema,rules in (({"required":["symbol"]},()),({"required":["symbol","symbol"]},(r,)),({"required":True},(r,)),({},(r,r))):
            with self.assertRaises(SchemaDenied):
                require_required(schema,rules)
