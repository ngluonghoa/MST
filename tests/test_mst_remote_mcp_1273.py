import unittest
from unittest.mock import patch
from scripts.mst_remote_mcp_runtime1189 import ArgumentRule
from scripts.mst_remote_mcp_schema1264 import SchemaDenied
from test_mst_remote_mcp_1250 import NOW
from test_mst_remote_mcp_1261 import reply
from test_mst_remote_mcp_1272 import strict_inventory

class RuntimeSchemaLifecycleTests(unittest.TestCase):
    def test_read_revalidates_and_drops_schema_on_terminal(self):
        g,t=strict_inventory()
        r=g.review_tool(t,(ArgumentRule("symbol","string",("FIXTURE",)),),NOW)
        original=g._schemas[t.name]
        with patch("http.client.HTTPSConnection") as net:
            g._schemas[t.name]=b'{"type":"object"}'
            with self.assertRaises(SchemaDenied):
                g.begin_read(r,{"symbol":"FIXTURE"},NOW)
            self.assertEqual(g.status()["phase"],"HELD")
            self.assertEqual(g._schemas,{})
            net.assert_not_called()
        h,t=strict_inventory()
        self.assertEqual(h._schemas[t.name],original)
        review=h.review_tool(t,(ArgumentRule("symbol","string",("FIXTURE",)),),NOW)
        p=h.begin_read(review,{"symbol":"FIXTURE"},NOW)
        data,receipt=h.complete_read(p,reply(),NOW)
        self.assertEqual(data,{"fixture":1})
        self.assertFalse(receipt["source_qualified"])
        self.assertEqual(h._schemas,{})
        j,t=strict_inventory()
        j.close()
        self.assertEqual(j._schemas,{})
